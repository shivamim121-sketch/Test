"""
Ojas HealthTech V3 - Production-Grade FastAPI Application
NABH-Compliant | AI-Powered | Multi-Tenant
"""

import os
import time
import uuid
import asyncio
import logging
from datetime import datetime, timezone
from contextlib import asynccontextmanager
from functools import wraps

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import inspect, text
from sqlalchemy.exc import SQLAlchemyError
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from app.core.database import engine, Base, AsyncSessionLocal
from app.core.config import settings
from app.core.cache import start_cache_cleanup_task

# Configure structured logging
logging.basicConfig(
    level=logging.INFO if not settings.DEBUG else logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("ojas")

# Rate limiter
limiter = Limiter(key_func=get_remote_address)


async def _seed_if_needed():
    """Run seed data in background after app startup - doesn't block."""
    try:
        await asyncio.sleep(2)
        from seed_data import seed
        async with AsyncSessionLocal() as seed_db:
            await seed(seed_db)
        logger.info("Seed data loaded (background)")
    except ImportError:
        logger.info("No seed_data.py found - skipping seed")
    except Exception as e:
        logger.warning(f"Seed data error (background): {e}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager - handles startup and shutdown."""
    logger.info(f"Starting Ojas V3 in {settings.ENVIRONMENT} mode")
    
    # Start background tasks
    cleanup_task = asyncio.create_task(start_cache_cleanup_task(interval_seconds=300))
    
    # Verify database connectivity
    try:
        async with engine.begin() as conn:
            def check_tables(sync_conn):
                inspector = inspect(sync_conn)
                return inspector.get_table_names()
            tables = await conn.run_sync(check_tables)
        logger.info(f"Database connected. Tables found: {len(tables)}")
    except SQLAlchemyError as e:
        logger.error(f"Database connection failed: {e}")
        tables = []
    
    # Auto-create tables if needed
    if "users" not in tables:
        logger.info("Tables not found - creating...")
        try:
            async with engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
            logger.info("Tables created successfully")
            # Queue seeding in background
            asyncio.create_task(_seed_if_needed())
        except Exception as e:
            logger.error(f"Failed to create tables: {e}")
    else:
        logger.info("All tables exist - ready")
    
    yield
    
    # Shutdown
    logger.info("Shutting down...")
    cleanup_task.cancel()
    try:
        await cleanup_task
    except asyncio.CancelledError:
        pass
    await engine.dispose()


# Create FastAPI app
app = FastAPI(
    title="Ojas V3 - Post-Discharge Recovery Monitoring",
    description="NABH-Compliant | AI-Powered | Multi-Tenant | AES-256 Encrypted",
    version="3.0.0",
    docs_url="/docs" if settings.docs_enabled else None,
    openapi_url="/openapi.json" if settings.docs_enabled else None,
    redoc_url=None,
    lifespan=lifespan,
)

# Rate limiter
app.state.limiter = limiter


# Custom rate limit exceeded handler
@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    return JSONResponse(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        content={
            "detail": "Rate limit exceeded. Please try again later.",
            "request_id": getattr(request.state, "request_id", "unknown"),
        },
        headers={"Retry-After": "60"},
    )


# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
    allow_headers=[
        "Authorization", "Content-Type", "Accept", "Origin",
        "X-Requested-With", "X-Request-ID", "X-API-Key",
    ],
    expose_headers=[
        "X-Request-ID", "X-RateLimit-Limit", "X-RateLimit-Remaining",
        "X-API-Version", "X-Process-Time",
    ],
    max_age=86400,
)

# Compression middleware (Brotli preferred, Gzip fallback)
try:
    from brotli_asgi import BrotliMiddleware
    app.add_middleware(BrotliMiddleware, minimum_size=1000, quality=4)
    logger.info("Brotli compression enabled")
except ImportError:
    logger.warning("brotli-asgi not installed, using Gzip only")

app.add_middleware(GZipMiddleware, minimum_size=1000)


# Request metadata middleware
@app.middleware("http")
async def add_request_metadata(request: Request, call_next):
    """Add request ID, timing, and API version headers."""
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    request.state.request_id = request_id
    start_time = time.time()
    
    response = await call_next(request)
    process_time = time.time() - start_time
    
    response.headers["X-Request-ID"] = request_id
    response.headers["X-Process-Time"] = str(round(process_time, 4))
    response.headers["X-API-Version"] = "3.0.0"
    
    # Log slow requests (>500ms for healthcare SLAs)
    if process_time > 0.5:
        logger.warning(
            f"Slow request: {request.method} {request.url.path} "
            f"took {process_time:.2f}s [{request_id}]"
        )
    
    return response


# Security headers middleware
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    """Add security headers to all responses."""
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
    # CSP header
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline' 'unsafe-eval'; "
        "style-src 'self' 'unsafe-inline' fonts.googleapis.com; "
        "font-src 'self' fonts.gstatic.com; "
        "img-src 'self' data: https:; "
        "connect-src 'self' https:;"
    )
    return response


# Exception handlers
@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError):
    req_id = getattr(request.state, "request_id", None)
    logger.error(f"Database error [{req_id}]: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "Database error occurred",
            "request_id": req_id,
        },
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    req_id = getattr(request.state, "request_id", None)
    logger.error(f"Unhandled error [{req_id}]: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "Internal server error",
            "request_id": req_id,
        },
    )


# Cache control decorator
def cache_control(max_age: int = 300):
    """Add Cache-Control headers to API responses."""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            response = await func(*args, **kwargs)
            if isinstance(response, JSONResponse):
                response.headers["Cache-Control"] = f"public, max-age={max_age}"
            return response
        return wrapper
    return decorator


# Import and register routers
from app.routers import auth, superadmin, hospitals, patients, escalations, reports, whatsapp

app.include_router(auth.router, prefix="/api/v1")
app.include_router(superadmin.router, prefix="/api/v1")
app.include_router(hospitals.router, prefix="/api/v1")
app.include_router(patients.router, prefix="/api/v1")
app.include_router(escalations.router, prefix="/api/v1")
app.include_router(reports.router, prefix="/api/v1")
app.include_router(whatsapp.router, prefix="/api/v1")


# Root endpoint
@app.api_route("/", methods=["GET", "HEAD"])
@cache_control(max_age=60)
async def root():
    return {
        "name": "Ojas V3 API",
        "version": "3.0.0",
        "status": "running",
        "environment": settings.ENVIRONMENT,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "docs": "/docs" if settings.docs_enabled else None,
    }


# Health check with retries
@app.get("/health")
@cache_control(max_age=10)
async def health():
    """Health check endpoint with database verification."""
    db_healthy = False
    last_error = None
    
    for attempt in range(3):
        try:
            async with engine.begin() as conn:
                result = await conn.execute(text("SELECT 1"))
                db_healthy = result.scalar() == 1
                break
        except Exception as e:
            last_error = str(e)
            if attempt < 2:
                await asyncio.sleep(0.5 * (attempt + 1))
    
    status_code = status.HTTP_200_OK if db_healthy else status.HTTP_503_SERVICE_UNAVAILABLE
    return JSONResponse(
        status_code=status_code,
        content={
            "status": "healthy" if db_healthy else "degraded",
            "database": "connected" if db_healthy else "disconnected",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        },
    )


# Cache stats endpoint (for monitoring)
@app.get("/metrics/cache")
async def cache_metrics():
    from app.core.cache import get_cache_stats
    return get_cache_stats()
