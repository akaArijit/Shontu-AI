"""FastAPI application factory for the local MFD dashboard."""

from __future__ import annotations

import logging
import signal
import sys
import time
import uuid
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from mfd_dashboard.api.health import router as health_router
from mfd_dashboard.api.routes import router
from mfd_dashboard.core.config import load_config, AppConfig
from mfd_dashboard.core.paths import ensure_directories
from mfd_dashboard.db.session import init_db, SessionLocal
from mfd_dashboard.tri_job_processor import TriJobProcessor, recover_stale_jobs
from mfd_dashboard.validation import ValidationError, format_validation_error
from mfd_dashboard.core.logging_config import (
    setup_logging,
    clear_request_context,
    set_request_context,
    get_request_id,
)

logger = logging.getLogger(__name__)

_FILE_FIELD_LABELS = {
    "clients_file": "Client Details",
    "folios_file": "Folios",
    "portfolio_file": "Portfolio Valuation",
    "transactions_file": "Transaction Statement",
    "file": "Benchmark level",
}

_tri_processor = None
_shutdown_event = None


def _seed_default_schemes() -> None:
    """Insert a small catalog of Indian-style fund names if the schemes table is empty.
    Skipped during automated test runs (detected via PYTEST_CURRENT_TEST or pytest in sys.modules)."""
    import sys, os
    if "pytest" in sys.modules or os.getenv("PYTEST_CURRENT_TEST"):
        return
    from mfd_dashboard.db.session import SessionLocal
    from mfd_dashboard.db.models import Scheme
    from mfd_dashboard.ingest.values import key_for_name

    default_funds = [
        "Apex Bluechip Fund",
        "Apex Flexi Cap Fund",
        "Apex Midcap Opportunities Fund",
        "Apex Small Cap 250 Fund",
        "Apex ELSS Tax Saver Fund",
        "Apex Hybrid Balanced Fund",
        "Apex Liquid Fund",
        "Apex Overnight Fund",
        "Apex Multi Asset Fund",
        "Apex PSU Equity Fund",
        "Apex Index Nifty 50 Fund",
    ]

    with SessionLocal() as db:
        if db.query(Scheme).first():
            return
        for name in default_funds:
            nk = key_for_name(name)
            scheme = Scheme(
                name=name,
                name_key=nk,
                normalized_name=nk,
            )
            db.add(scheme)
        db.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler with graceful startup and shutdown."""
    global _tri_processor, _shutdown_event
    
    # Startup
    logger = logging.getLogger(__name__)
    logger.info("Starting application...")
    
    # Load and validate configuration
    config = load_config()
    errors = config.validate()
    if errors:
        for error in errors:
            logger.error("Configuration error: %s", error)
        if config.is_production:
            for error in errors:
                logger.critical("Production configuration error: %s", error)
            raise RuntimeError("Configuration validation failed: " + "; ".join(errors))
    
    ensure_directories()
    init_db()
    _seed_default_schemes()
    
    # Start background TRI job processor
    global _tri_processor, _shutdown_event
    _tri_processor = TriJobProcessor(SessionLocal())
    _shutdown_event = asyncio.Event()
    
    # Run processor in background task
    import asyncio
    processor_task = asyncio.create_task(_run_processor())
    
    logger.info("Application startup complete")
    
    try:
        yield
    finally:
        # Shutdown
        logger.info("Shutting down application...")
        
        # Signal shutdown to background processor
        if _tri_processor:
            _tri_processor.shutdown()
        
        if _shutdown_event:
            _shutdown_event.set()
        
        logger.info("Application shutdown complete")


async def _run_processor():
    """Run the TRI job processor in a background task."""
    global _tri_processor, _shutdown_event
    
    try:
        # Recover stale jobs on startup
        if _tri_processor:
            _tri_processor._recover_stale_jobs()
        
        while not _shutdown_event.is_set():
            try:
                if _tri_processor and not _tri_processor.process_next_job():
                    await asyncio.sleep(5)  # POLL_INTERVAL_SECONDS
            except Exception as e:
                logger.exception("Error in job processor loop: %s", e)
                await asyncio.sleep(5)
    except asyncio.CancelledError:
        logger.info("TRI job processor cancelled")
    except Exception as e:
        logger.exception("Error in job processor: %s", e)
    finally:
        logger.info("TRI job processor stopped")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    # Load configuration early
    config = load_config()
    
    # Setup logging first
    setup_logging(config)
    
    app = FastAPI(
        title=config.app_name,
        version=config.app_version,
        description="Local, privacy-first mutual fund distributor dashboard.",
        debug=config.debug,
        docs_url="/docs" if not config.is_production else None,
        redoc_url="/redoc" if not config.is_production else None,
    )
    
    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=config.cors.allowed_origins,
        allow_credentials=config.cors.allow_credentials,
        allow_methods=config.cors.allow_methods,
        allow_headers=config.cors.allow_headers,
    )
    
    # Add request ID middleware
    @app.middleware("http")
    async def add_request_id(request: Request, call_next):
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        user_id = None
        user_role = None
        
        # Extract user info from request state if available
        if hasattr(request.state, "user"):
            user = request.state.user
            user_id = getattr(user, "id", None)
            user_role = getattr(user, "role", None)
        
        set_request_context(
            request_id=request_id,
            user_id=user_id,
            user_role=user_role,
        )
        
        try:
            response = await call_next(request)
            response.headers["X-Request-ID"] = get_request_id() or ""
            return response
        finally:
            clear_request_context()
    
    # Add rate limiting middleware
    @app.middleware("http")
    async def rate_limit_middleware(request: Request, call_next):
        # Skip rate limiting for health endpoints
        if request.url.path in ["/healthz", "/readyz", "/startupz", "/health"]:
            return await call_next(request)
        
        try:
            from mfd_dashboard.rate_limiter import apply_rate_limit, normalize_endpoint
            endpoint = normalize_endpoint(request.url.path)
            rate_limit_headers = apply_rate_limit(request, request.url.path)
            
            response = await call_next(request)
            
            # Add rate limit headers to response
            for key, value in rate_limit_headers.items():
                response.headers[key] = value
            return response
        except Exception:
            # If rate limiting fails, allow request through but log the error
            logger = logging.getLogger(__name__)
            logger.exception("Rate limiting error")
            return await call_next(request)
    
    # Request ID middleware for logging correlation
    @app.middleware("http")
    async def logging_middleware(request: Request, call_next):
        start_time = time.perf_counter()
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        
        set_request_context(request_id=request_id)
        
        try:
            response = await call_next(request)
            response.headers["X-Request-ID"] = get_request_id() or ""
            return response
        finally:
            duration_ms = (time.perf_counter() - start_time) * 1000
            logger = logging.getLogger(__name__)
            logger.info(
                "Request completed",
                extra={
                    "endpoint": request.url.path,
                    "method": request.method,
                    "status_code": getattr(response, "status_code", 0),
                    "duration_ms": round((time.perf_counter() - start_time) * 1000, 2),
                },
            )
            clear_request_context()
            return response
    
    # Exception handlers
    @app.exception_handler(ValidationError)
    async def validation_error(
        _request: Request,
        exc: ValidationError,
    ) -> JSONResponse:
        """Handle custom validation errors with field-level details."""
        return JSONResponse(
            status_code=422,
            content=format_validation_error(exc.errors),
        )

    @app.exception_handler(RequestValidationError)
    async def request_validation_error(
        _request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        messages: list[str] = []
        for error in exc.errors():
            location = [str(item) for item in error.get("loc", [])]
            field = location[-1] if location else ""
            label = _FILE_FIELD_LABELS.get(field)
            if label and error.get("type") == "missing":
                messages.append(
                    f"{label} file is missing. Select all four files before "
                    "previewing the import."
                    if field
                    in {
                        "clients_file",
                        "folios_file",
                        "portfolio_file",
                        "transactions_file",
                    }
                    else f"{label} file is missing."
                )
            elif label:
                messages.append(f"{label} file is invalid.")
            else:
                messages.append(
                    f"{field or 'Request'} is invalid: "
                    f"{error.get('msg', 'check the value and try again.')}"
                )
        return JSONResponse(
            status_code=422,
            content={
                "detail": " ".join(dict.fromkeys(messages))
                or "The request is missing a required file or value."
            },
        )

    @app.exception_handler(Exception)
    async def unhandled_exception(
        request: Request,
        exc: Exception,
    ) -> JSONResponse:
        logger = logging.getLogger(__name__)
        logger.error(
            "Unhandled error while handling %s",
            request.url.path,
            exc_info=exc,
        )
        return JSONResponse(
            status_code=500,
            content={
                "detail": (
                    "Something went wrong while processing this request. "
                    "Your existing local snapshot was not changed. "
                    "Check the file formats and try again."
                )
            },
        )

    # Register routers
    app.include_router(health_router)
    app.include_router(router)
    
    # Add signal handlers for graceful shutdown
    def signal_handler(signum, frame):
        logger = logging.getLogger(__name__)
        logger.info("Received signal %s, initiating graceful shutdown...", signum)
        sys.exit(0)
    
    signal.signal(signal.SIGTERM, signal_handler)
    signal.signal(signal.SIGINT, signal_handler)
    
    @app.get("/")
    def root() -> dict:
        config = get_config()
        return {
            "service": config.app_name,
            "version": config.app_version,
            "status": "operational",
            "docs": "/docs" if not config.is_production else None,
            "privacy": "Local only. No client data is sent to external services.",
        }

    return app


# For backward compatibility
_app = None


def create_app() -> FastAPI:
    """Create and configure the FastAPI application (for backward compatibility)."""
    global _app
    if _app is None:
        _app = _create_app()
    return _app


def _create_app() -> FastAPI:
    """Internal function to create the app without singleton logic."""
    config = load_config()
    
    # Setup logging first
    setup_logging(config)
    
    app = FastAPI(
        title=config.app_name,
        version=config.app_version,
        description="Local, privacy-first mutual fund distributor dashboard.",
        debug=config.debug,
        docs_url="/docs" if not config.is_production else None,
        redoc_url="/redoc" if not config.is_production else None,
    )
    
    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=config.cors.allowed_origins,
        allow_credentials=config.cors.allow_credentials,
        allow_methods=config.cors.allow_methods,
        allow_headers=config.cors.allow_headers,
    )
    
    # Add request ID middleware
    @app.middleware("http")
    async def add_request_id(request: Request, call_next):
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        user_id = None
        user_role = None
        
        # Extract user info from request state if available
        if hasattr(request.state, "user"):
            user = request.state.user
            user_id = getattr(user, "id", None)
            user_role = getattr(user, "role", None)
        
        set_request_context(
            request_id=request_id,
            user_id=user_id,
            user_role=user_role,
        )
        
        try:
            response = await call_next(request)
            response.headers["X-Request-ID"] = get_request_id() or ""
            return response
        finally:
            clear_request_context()
    
    # Add rate limiting middleware
    @app.middleware("http")
    async def rate_limit_middleware(request: Request, call_next):
        # Skip rate limiting for health endpoints
        if request.url.path in ["/healthz", "/readyz", "/startupz", "/health"]:
            return await call_next(request)
        
        try:
            from mfd_dashboard.rate_limiter import apply_rate_limit, normalize_endpoint
            endpoint = normalize_endpoint(request.url.path)
            rate_limit_headers = apply_rate_limit(request, request.url.path)
            
            response = await call_next(request)
            
            # Add rate limit headers to response
            for key, value in rate_limit_headers.items():
                response.headers[key] = value
            return response
        except Exception:
            # If rate limiting fails, allow request through but log the error
            logger = logging.getLogger(__name__)
            logger.exception("Rate limiting error")
            return await call_next(request)
    
    # Request ID middleware for logging correlation
    @app.middleware("http")
    async def logging_middleware(request: Request, call_next):
        start_time = time.perf_counter()
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        
        set_request_context(request_id=request_id)
        
        try:
            response = await call_next(request)
            response.headers["X-Request-ID"] = get_request_id() or ""
            return response
        finally:
            duration_ms = (time.perf_counter() - start_time) * 1000
            logger = logging.getLogger(__name__)
            logger.info(
                "Request completed",
                extra={
                    "endpoint": request.url.path,
                    "method": request.method,
                    "status_code": getattr(response, "status_code", 0),
                    "duration_ms": round((time.perf_counter() - start_time) * 1000, 2),
                },
            )
            clear_request_context()
            return response
    
    # Exception handlers
    @app.exception_handler(ValidationError)
    async def validation_error(
        _request: Request,
        exc: ValidationError,
    ) -> JSONResponse:
        """Handle custom validation errors with field-level details."""
        return JSONResponse(
            status_code=422,
            content=format_validation_error(exc.errors),
        )

    @app.exception_handler(RequestValidationError)
    async def request_validation_error(
        _request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        messages: list[str] = []
        for error in exc.errors():
            location = [str(item) for item in error.get("loc", [])]
            field = location[-1] if location else ""
            label = _FILE_FIELD_LABELS.get(field)
            if label and error.get("type") == "missing":
                messages.append(
                    f"{label} file is missing. Select all four files before "
                    "previewing the import."
                    if field
                    in {
                        "clients_file",
                        "folios_file",
                        "portfolio_file",
                        "transactions_file",
                    }
                    else f"{label} file is missing."
                )
            elif label:
                messages.append(f"{label} file is invalid.")
            else:
                messages.append(
                    f"{field or 'Request'} is invalid: "
                    f"{error.get('msg', 'check the value and try again.')}"
                )
        return JSONResponse(
            status_code=422,
            content={
                "detail": " ".join(dict.fromkeys(messages))
                or "The request is missing a required file or value."
            },
        )

    @app.exception_handler(Exception)
    async def unhandled_exception(
        request: Request,
        exc: Exception,
    ) -> JSONResponse:
        logger = logging.getLogger(__name__)
        logger.error(
            "Unhandled error while handling %s",
            request.url.path,
            exc_info=exc,
        )
        return JSONResponse(
            status_code=500,
            content={
                "detail": (
                    "Something went wrong while processing this request. "
                    "Your existing local snapshot was not changed. "
                    "Check the file formats and try again."
                )
            },
        )

    # Register routers
    app.include_router(health_router)
    app.include_router(router)
    
    # Add signal handlers for graceful shutdown
    def signal_handler(signum, frame):
        logger = logging.getLogger(__name__)
        logger.info("Received signal %s, initiating graceful shutdown...", signum)
        sys.exit(0)
    
    signal.signal(signal.SIGTERM, signal_handler)
    signal.signal(signal.SIGINT, signal_handler)
    
    @app.get("/")
    def root() -> dict:
        config = get_config()
        return {
            "service": config.app_name,
            "version": config.app_version,
            "status": "operational",
            "docs": "/docs" if not config.is_production else None,
            "privacy": "Local only. No client data is sent to external services.",
        }

    return app


# For backward compatibility
_app = None


def get_app() -> FastAPI:
    """Get or create the FastAPI application (singleton)."""
    global _app
    if _app is None:
        _app = _create_app()
    return _app


def _create_app() -> FastAPI:
    """Internal function to create the app without singleton logic."""
    config = load_config()
    
    # Setup logging first
    setup_logging(config)
    
    app = FastAPI(
        title=config.app_name,
        version=config.app_version,
        description="Local, privacy-first mutual fund distributor dashboard.",
        debug=config.debug,
        docs_url="/docs" if not config.is_production else None,
        redoc_url="/redoc" if not config.is_production else None,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=config.cors.allowed_origins,
        allow_credentials=config.cors.allow_credentials,
        allow_methods=config.cors.allow_methods,
        allow_headers=config.cors.allow_headers,
    )
    app.include_router(health_router)
    app.include_router(router)
    return app


# For backward compatibility
app = get_app()