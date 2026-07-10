"""
Ojas HealthTech - Lightweight In-Memory Cache
Production note: Replace with Redis (Upstash) for multi-instance deployments.
"""

import time
import asyncio
import logging
from functools import wraps
from typing import Any, Optional

logger = logging.getLogger(__name__)

# In-memory cache store: {key: {"value": Any, "expires": float}}
_cache: dict[str, dict[str, Any]] = {}
_lock = asyncio.Lock()


def cache_result(ttl_seconds: int = 60):
    """Decorator to cache async function results."""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Build cache key from function name + arguments
            key_parts = [func.__name__]
            for arg in args:
                try:
                    key_parts.append(str(arg))
                except Exception:
                    pass
            for k in sorted(kwargs.keys()):
                try:
                    key_parts.append(f"{k}={kwargs[k]}")
                except Exception:
                    pass
            cache_key = ":".join(key_parts)
            
            # Check cache
            cached = _cache.get(cache_key)
            if cached and cached["expires"] > time.time():
                return cached["value"]
            
            # Execute and cache
            result = await func(*args, **kwargs)
            _cache[cache_key] = {"value": result, "expires": time.time() + ttl_seconds}
            return result
        return wrapper
    return decorator


def invalidate_cache(pattern: Optional[str] = None) -> int:
    """Invalidate cache entries matching a pattern. Returns count cleared."""
    global _cache
    if pattern is None:
        count = len(_cache)
        _cache.clear()
        return count
    keys_to_remove = [k for k in _cache if pattern in k]
    for k in keys_to_remove:
        del _cache[k]
    return len(keys_to_remove)


def get_cache_stats() -> dict:
    """Get cache statistics for monitoring."""
    now = time.time()
    total = len(_cache)
    expired = sum(1 for v in _cache.values() if v["expires"] <= now)
    active = total - expired
    # Cleanup expired
    global _cache
    _cache = {k: v for k, v in _cache.items() if v["expires"] > now}
    return {"total_keys": total, "active_keys": active, "expired_keys": expired}


async def start_cache_cleanup_task(interval_seconds: int = 300):
    """Background task to clean expired cache entries."""
    while True:
        await asyncio.sleep(interval_seconds)
        try:
            now = time.time()
            expired_keys = [k for k, v in _cache.items() if v["expires"] <= now]
            for k in expired_keys:
                del _cache[k]
            if expired_keys:
                logger.info(f"Cache cleanup: removed {len(expired_keys)} expired entries")
        except Exception as e:
            logger.error(f"Cache cleanup error: {e}")
