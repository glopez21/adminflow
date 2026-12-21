"""
FastAPI Application Entry Point for AdminFlow.

This module initializes and configures the FastAPI application that serves
as the REST API for the AdminFlow Active Directory automation system.

Key Features:
- Async-first API design using FastAPI
- CORS middleware for cross-origin requests
- Modular router structure for different domains
- Structured logging with lifespan management
- Global exception handling
- Rate limiting via slowapi

The API provides endpoints for:
- User management (/api/users)
- Group management (/api/groups)
- Health checks (/api/health)
- Security audits (/api/security)
- User migration (/api/migration)
- System inventory (/api/systems)

Usage:
    uvicorn src.api.main:app --host 0.0.0.0 --port 8000

Or simply:
    python -m src.api.main

API Documentation:
    Once running, visit http://localhost:8000/docs for interactive Swagger UI
    Or http://localhost:8000/redoc for ReDoc documentation
"""

import logging
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

import config.settings as settings

# Import route modules - each handles a specific domain
from src.api.middleware.auth import enforce_auth
from src.api.routes import auth, directory, groups, health, migration, security, systems, users

# Utility imports
from src.db.session import init_db
from src.utils.ad_connection import close_all_pool_connections
from src.utils.log_config import configure_logging

# ============================================================================
# RATE LIMITER
# ============================================================================

limiter = Limiter(key_func=get_remote_address)

# ============================================================================
# LIFESPAN CONTEXT MANAGER
# ============================================================================


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manage application lifecycle events.

    Startup: Initialize logging, validate configuration.
    Shutdown: Close pooled connections, cleanup resources.
    """
    # STARTUP
    configure_logging(settings.LOG_FILE)

    init_db()

    logging.info("=" * 60)
    logging.info("AdminFlow API Starting Up")
    logging.info(f"AD Server: {settings.AD_SERVER}")
    logging.info(f"Base DN: {settings.AD_BASE_DN}")
    logging.info("=" * 60)

    yield

    # SHUTDOWN
    logging.info("AdminFlow API Shutting Down...")
    close_all_pool_connections()
    logging.info("All pooled connections closed")
    logging.info("=" * 60)


# ============================================================================
# APPLICATION FACTORY
# ============================================================================

app = FastAPI(
    title="AdminFlow API",
    description="""
    ## Overview
    AdminFlow provides a comprehensive REST API for managing Microsoft
    Active Directory environments. It enables automation of user management,
    group operations, security audits, and system inventory tasks.

    ## Authentication
    The API supports two authentication methods:
    - **API Keys**: Use 'X-API-Key' header or 'api_key' query parameter
    - **JWT Tokens**: Obtain via /api/auth/token endpoint

    ## Rate Limiting
    Rate limiting is enforced globally. Default: 60 requests/minute per IP.

    ## Error Handling
    All endpoints return consistent JSON error responses with:
    - 400: Bad Request (invalid input)
    - 401: Unauthorized (invalid/missing credentials)
    - 403: Forbidden (insufficient permissions)
    - 404: Not Found (resource doesn't exist)
    - 429: Too Many Requests (rate limit exceeded)
    - 500: Internal Server Error
    """,
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)  # type: ignore[arg-type]


# ============================================================================
# MIDDLEWARE CONFIGURATION
# ============================================================================

# CORS (Cross-Origin Resource Sharing) Middleware
# Origins are read from settings — defaults to empty list (reject all cross-origin)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ALLOWED_ORIGINS,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH"],
    allow_headers=["*"],
)


# ============================================================================
# ROUTER REGISTRATION
# ============================================================================

# Every domain router is authenticated at registration time. Only the token
# endpoint, root/status, and the OpenAPI/docs routes remain public.
# ``enforce_auth`` additionally requires write scope for mutations.
protected = [Depends(enforce_auth)]

app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(users.router, prefix="/api/users", tags=["Users"], dependencies=protected)
app.include_router(directory.router, prefix="/api/directory", tags=["Directory"], dependencies=protected)
app.include_router(groups.router, prefix="/api/groups", tags=["Groups"], dependencies=protected)
app.include_router(health.router, prefix="/api/health", tags=["Health"], dependencies=protected)
app.include_router(security.router, prefix="/api/security", tags=["Security"], dependencies=protected)
app.include_router(migration.router, prefix="/api/migration", tags=["Migration"], dependencies=protected)
app.include_router(systems.router, prefix="/api/systems", tags=["Systems"], dependencies=protected)


# ============================================================================
# ROOT ENDPOINTS
# ============================================================================


@app.get("/")
async def root():
    """Root endpoint returning API status information."""
    return {
        "service": "AdminFlow API",
        "version": "1.0.0",
        "status": "running",
        "message": "Welcome to AdminFlow. Visit /docs for API documentation.",
    }


@app.get("/api/status")
async def status():
    """API status endpoint with AD configuration details."""
    return {
        "status": "healthy",
        "ad_server": settings.AD_SERVER,
        "base_dn": settings.AD_BASE_DN,
        "default_ou": settings.DEFAULT_OU,
    }


# ============================================================================
# GLOBAL EXCEPTION HANDLER
# ============================================================================


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler for unhandled errors."""
    logging.error(
        f"Unhandled exception on {request.url.path}: {exc}",
        exc_info=True,
    )
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error occurred", "type": "server_error"},
    )


# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
