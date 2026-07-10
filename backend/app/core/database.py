"""
Ojas HealthTech - Async Database Configuration
Production-grade connection pooling with Supabase SSL support.
"""

import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from sqlalchemy.pool import NullPool
from app.core.config import settings

_IS_PROD = settings.is_production

# Supabase requires SSL in production
connect_args = {}
if _IS_PROD and "supabase" in settings.DATABASE_URL.lower():
    connect_args["ssl"] = "require"

# Determine if we should use NullPool (for serverless/Render free tier)
use_null_pool = os.getenv("DATABASE_USE_NULLPOOL", "false").lower() == "true"

if use_null_pool:
    engine = create_async_engine(
        settings.DATABASE_URL,
        echo=settings.DEBUG,
        future=True,
        poolclass=NullPool,
        pool_pre_ping=True,
        connect_args=connect_args,
    )
else:
    # Production-grade connection pooling
    engine = create_async_engine(
        settings.DATABASE_URL,
        echo=settings.DEBUG,
        future=True,
        pool_pre_ping=True,
        pool_recycle=settings.DATABASE_POOL_RECYCLE,
        pool_size=settings.DATABASE_POOL_SIZE,
        max_overflow=settings.DATABASE_MAX_OVERFLOW,
        connect_args=connect_args,
    )

# Session factory with optimized settings
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,  # Better performance for async
    autoflush=False,         # Manual flush control
)

# Base class for all models
Base = declarative_base()


async def get_db():
    """Dependency to get database session with automatic cleanup."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def get_db_with_retry(max_retries: int = 3, retry_delay: float = 0.5):
    """Get database session with retry logic for resilient connections."""
    last_error = None
    for attempt in range(max_retries):
        session = AsyncSessionLocal()
        try:
            # Test connection
            from sqlalchemy import text
            await session.execute(text("SELECT 1"))
            return session
        except Exception as e:
            last_error = e
            await session.close()
            if attempt < max_retries - 1:
                import asyncio
                await asyncio.sleep(retry_delay * (attempt + 1))
    raise last_error
