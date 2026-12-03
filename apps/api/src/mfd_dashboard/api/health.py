"""Health check endpoints for production deployment."""

from __future__ import annotations

import time
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Response, status
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.orm import Session

from mfd_dashboard.api.health_redis import check_redis_health
from mfd_dashboard.core.config import get_config
from mfd_dashboard.db.session import SessionLocal, engine
from mfd_dashboard.db.session import get_db as get_db_dep
from mfd_dashboard.rate_limiter import get_redis_client

router = APIRouter(prefix="", tags=["health"])


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    service: str
    version: str
    timestamp: str


class ReadinessResponse(BaseModel):
    """Readiness check response."""
    status: str
    checks: dict[str, dict[str, Any]]
    timestamp: str


class StartupResponse(BaseModel):
    """Startup check response."""
    status: str
    timestamp: str


@router.get("/healthz", response_model=HealthResponse, include_in_schema=False)
async def liveness_check() -> HealthResponse:
    """
    Liveness probe - indicates if the application is running.
    Should not check external dependencies.
    """
    return HealthResponse(
        status="alive",
        service="mfd-dashboard-api",
        version=get_config().app_version,
        timestamp=datetime.now(timezone.utc).isoformat(),
    )


@router.get("/readyz", response_model=ReadinessResponse)
async def readiness_check(response: Response, db: Session = Depends(get_db_dep)) -> ReadinessResponse:
    """
    Readiness probe - indicates if the application is ready to serve traffic.
    Checks database connectivity and Redis (if configured).
    """
    config = get_config()
    checks = {}
    overall_healthy = True
    
    # Check database connectivity
    db_start = time.perf_counter()
    try:
        db.execute(text("SELECT 1"))
        db_latency = (time.perf_counter() - db_start) * 1000
        checks["database"] = {
            "status": "healthy",
            "latency_ms": round(db_latency, 2),
        }
    except Exception as e:
        checks["database"] = {
            "status": "unhealthy",
            "error": str(e),
        }
        overall_healthy = False
    
    # Check Redis connectivity if Redis is configured
    redis_client = get_redis_client()
    if redis_client:
        redis_start = time.perf_counter()
        try:
            redis_healthy = await check_redis_health()
            redis_latency = (time.perf_counter() - redis_start) * 1000
            checks["redis"] = {
                "status": "healthy" if redis_healthy else "unhealthy",
                "latency_ms": round(redis_latency, 2) if redis_healthy else None,
            }
            if not redis_healthy:
                overall_healthy = False
        except Exception as e:
            checks["redis"] = {
                "status": "unhealthy",
                "error": str(e),
            }
            overall_healthy = False
    else:
        checks["redis"] = {
            "status": "not_configured",
        }
    
    # Check database connection pool
    try:
        pool = engine.pool
        checks["connection_pool"] = {
            "status": "healthy",
            "size": pool.size(),
            "checked_in": pool.checkedin(),
            "checked_out": pool.checkedout(),
            "overflow": pool.overflow(),
        }
    except Exception as e:
        checks["connection_pool"] = {
            "status": "unhealthy",
            "error": str(e),
        }
    
    status_code = status.HTTP_200_OK if overall_healthy else status.HTTP_503_SERVICE_UNAVAILABLE
    return Response(
        content=ReadinessResponse(
            status="ready" if overall_healthy else "not_ready",
            checks=checks,
            timestamp=datetime.now(timezone.utc).isoformat(),
        ).model_dump_json(),
        status_code=status_code,
        media_type="application/json",
    )


@router.get("/startupz")
async def startup_check() -> StartupResponse:
    """
    Startup probe - indicates if the application has started successfully.
    Useful for slow-starting applications.
    """
    return StartupResponse(
        status="started",
        timestamp=datetime.now(timezone.utc).isoformat(),
    )


@router.get("/health", response_model=HealthResponse, include_in_schema=False)
async def health_check() -> HealthResponse:
    """
    Legacy health endpoint for backward compatibility.
    """
    return HealthResponse(
        status="healthy",
        service="mfd-dashboard-api",
        version=get_config().app_version,
        timestamp=datetime.now(timezone.utc).isoformat(),
    )