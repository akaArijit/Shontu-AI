"""Structured logging configuration with request ID correlation."""

from __future__ import annotations

import json
import logging
import sys
import uuid
from contextvars import ContextVar
from datetime import datetime, timezone
from typing import Any, Optional

from mfd_dashboard.core.config import get_config
from mfd_dashboard.masking import mask_sensitive_data

# Context variables for request correlation
request_id_var: ContextVar[Optional[str]] = ContextVar("request_id", default=None)
user_id_var: ContextVar[Optional[str]] = ContextVar("user_id", default=None)
user_role_var: ContextVar[Optional[str]] = ContextVar("user_role", default=None)


class RequestIdFilter(logging.Filter):
    """Add request ID and user context to log records."""
    
    def filter(self, record: logging.LogRecord) -> bool:
        request_id = request_id_var.get()
        if request_id:
            record.request_id = request_id
        else:
            record.request_id = "-"
        
        user_id = user_id_var.get()
        if user_id:
            record.user_id = user_id
        else:
            record.user_id = "-"
        
        user_role = user_role_var.get()
        if user_role:
            record.user_role = user_role
        else:
            record.user_role = "-"
        
        return True


class JsonFormatter(logging.Formatter):
    """JSON log formatter with structured fields."""
    
    def __init__(self, include_request_id: bool = True, include_user_id: bool = True, mask_sensitive: bool = True):
        super().__init__()
        self.include_request_id = include_request_id
        self.include_user_id = include_user_id
        self.mask_sensitive = mask_sensitive
    
    def format(self, record: logging.LogRecord) -> str:
        log_data = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }
        
        # Add request correlation fields
        if self.include_request_id:
            request_id = getattr(record, "request_id", "-")
            if request_id:
                log_data["request_id"] = request_id
        
        if self.include_user_id:
            user_id = getattr(record, "user_id", "-")
            if user_id and user_id != "-":
                log_data["user_id"] = user_id
            
            user_role = getattr(record, "user_role", "-")
            if user_role and user_role != "-":
                log_data["user_role"] = user_role
        
        # Add HTTP context if available
        if hasattr(record, "endpoint"):
            log_data["endpoint"] = record.endpoint
        if hasattr(record, "method"):
            log_data["method"] = record.method
        if hasattr(record, "status_code"):
            log_data["status_code"] = record.status_code
        if hasattr(record, "duration_ms"):
            log_data["duration_ms"] = record.duration_ms
        if hasattr(record, "error_code"):
            log_data["error_code"] = record.error_code
        
        # Add exception info if present
        if record.exc_info:
            record.exc_text = self.formatException(record.exc_info)
            log_data["exception"] = record.exc_text
        
        # Add extra fields
        extra_fields = {}
        for key, value in record.__dict__.items():
            if key not in {
                "name", "msg", "args", "created", "filename", "funcName",
                "levelname", "levelno", "lineno", "module", "msecs",
                "message", "name", "pathname", "process", "processName",
                "relativeCreated", "thread", "threadName", "exc_info",
                "exc_text", "stack_info", "request_id", "user_id", "user_role",
                "endpoint", "method", "status_code", "duration_ms", "error_code"
            }:
                extra_fields[key] = value
        
        if extra_fields:
            log_data["extra"] = extra_fields
        
        # Mask sensitive data if enabled
        if self.mask_sensitive:
            from mfd_dashboard.masking import mask_sensitive_data
            log_data = mask_sensitive_data(log_data)
        
        return json.dumps(log_data, ensure_ascii=False)


class PlainFormatter(logging.Formatter):
    """Human-readable plain text formatter."""
    
    def format(self, record: logging.LogRecord) -> str:
        request_id = getattr(record, "request_id", "-")
        user_id = getattr(record, "user_id", "-")
        
        base = super().format(record)
        if request_id != "-":
            base = f"[{record.request_id}] {base}"
        if record.user_id != "-":
            base = f"[user:{record.user_id}] {base}"
        return base


def setup_logging(config: Optional["AppConfig"] = None) -> None:
    """Configure application logging."""
    if config is None:
        from mfd_dashboard.core.config import get_config
        config = get_config()
    
    logging_config = config.logging
    
    # Create handlers
    handlers = []
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, logging_config.level.upper()))
    
    if logging_config.format.lower() == "json":
        console_handler.setFormatter(JsonFormatter(
            include_request_id=logging_config.include_request_id,
            include_user_id=logging_config.include_user_id,
            mask_sensitive=logging_config.mask_sensitive,
        ))
    else:
        console_handler.setFormatter(PlainFormatter(
            "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
        ))
    
    console_handler.addFilter(RequestIdFilter())
    handlers.append(console_handler)
    
    # File handler if configured
    if logging_config.log_file:
        from logging.handlers import RotatingFileHandler
        file_handler = RotatingFileHandler(
            logging_config.log_file,
            maxBytes=logging_config.max_bytes,
            backupCount=logging_config.backup_count,
            encoding="utf-8",
        )
        file_handler.setLevel(getattr(logging, logging_config.level.upper()))
        file_handler.setFormatter(JsonFormatter(
            include_request_id=logging_config.include_request_id,
            include_user_id=logging_config.include_user_id,
            mask_sensitive=logging_config.mask_sensitive,
        ))
        file_handler.addFilter(RequestIdFilter())
        handlers.append(file_handler)
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, logging_config.level.upper()))
    root_logger.handlers.clear()
    for handler in handlers:
        root_logger.addHandler(handler)
    
    # Set specific logger levels
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.pool").setLevel(logging.WARNING)
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    
    # Apply request ID filter to all handlers
    for handler in handlers:
        handler.addFilter(RequestIdFilter())


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance with the given name."""
    return logging.getLogger(name)


def set_request_context(
    request_id: Optional[str] = None,
    user_id: Optional[str] = None,
    user_role: Optional[str] = None,
) -> None:
    """Set request context for logging."""
    if request_id is None:
        request_id = str(uuid.uuid4())
    request_id_var.set(request_id)
    if user_id is not None:
        user_id_var.set(user_id)
    if user_role is not None:
        user_role_var.set(user_role)


def clear_request_context() -> None:
    """Clear request context."""
    request_id_var.set(None)
    user_id_var.set(None)
    user_role_var.set(None)


def get_request_id() -> Optional[str]:
    """Get current request ID."""
    return request_id_var.get()


def get_user_id() -> Optional[str]:
    """Get current user ID."""
    return user_id_var.get()