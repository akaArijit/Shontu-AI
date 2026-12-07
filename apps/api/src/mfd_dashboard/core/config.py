"""Production-ready configuration management."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Optional

from mfd_dashboard.core.paths import DATABASE_PATH


class Environment(str, Enum):
    """Application environment."""
    DEVELOPMENT = "development"
    TESTING = "testing"
    PRODUCTION = "production"


@dataclass(frozen=True)
class DatabaseConfig:
    """Database configuration."""
    url: str
    pool_size: int = 5
    max_overflow: int = 10
    pool_timeout: int = 30
    pool_recycle: int = 1800
    pool_pre_ping: bool = True
    echo: bool = False


@dataclass(frozen=True)
class RedisConfig:
    """Redis configuration."""
    url: Optional[str] = None
    max_connections: int = 10
    socket_timeout: int = 5
    socket_connect_timeout: int = 5
    decode_responses: bool = True


@dataclass(frozen=True)
class CorsConfig:
    """CORS configuration."""
    allowed_origins: list[str] = field(default_factory=lambda: [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
    ])
    allow_credentials: bool = False
    allow_methods: list[str] = field(default_factory=lambda: ["*"])
    allow_headers: list[str] = field(default_factory=lambda: ["*"])


@dataclass(frozen=True)
class RateLimitConfig:
    """Rate limiting configuration."""
    requests_per_minute: int = 30
    requests_per_hour: int = 500
    admin_requests_per_minute: int = 120
    admin_requests_per_hour: int = 2000
    redis_url: Optional[str] = None


@dataclass(frozen=True)
class LoggingConfig:
    """Logging configuration."""
    level: str = "INFO"
    format: str = "json"
    include_request_id: bool = True
    include_user_id: bool = True
    mask_sensitive: bool = True
    log_file: Optional[str] = None
    max_bytes: int = 10_485_760  # 10MB
    backup_count: int = 5


@dataclass(frozen=True)
class FileUploadConfig:
    """File upload configuration."""
    max_file_size: int = 25 * 1024 * 1024  # 25MB
    upload_chunk_size: int = 1024 * 1024  # 1MB
    allowed_extensions: tuple[str, ...] = (".xlsx", ".csv")
    temp_dir: Optional[str] = None


@dataclass(frozen=True)
class HealthConfig:
    """Health check configuration."""
    database_timeout: int = 5
    redis_timeout: int = 3
    liveness_path: str = "/healthz"
    readiness_path: str = "/readyz"
    startup_path: str = "/startupz"


@dataclass(frozen=True)
class AppConfig:
    """Main application configuration."""
    environment: Environment = Environment.DEVELOPMENT
    app_name: str = "MFD Portfolio Dashboard"
    app_version: str = "0.2.0"
    api_prefix: str = "/api/v1"
    debug: bool = False
    secret_key: str = ""
    api_key_prefix: str = "mfd_"
    api_key_length: int = 32
    import_locked: bool = True  # When true, import confirmation is disabled
    
    database: DatabaseConfig = field(default_factory=lambda: DatabaseConfig(
        url=f"sqlite:///{DATABASE_PATH.as_posix()}"
    ))
    redis: RedisConfig = field(default_factory=RedisConfig)
    cors: CorsConfig = field(default_factory=CorsConfig)
    rate_limit: RateLimitConfig = field(default_factory=RateLimitConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)
    file_upload: FileUploadConfig = field(default_factory=FileUploadConfig)
    health: HealthConfig = field(default_factory=HealthConfig)
    
    # Computed properties
    is_production: bool = field(default=False, init=False)
    is_development: bool = field(default=True, init=False)
    is_testing: bool = field(default=False, init=False)
    
    def __post_init__(self):
        object.__setattr__(self, "is_production", self.environment == Environment.PRODUCTION)
        object.__setattr__(self, "is_development", self.environment == Environment.DEVELOPMENT)
        object.__setattr__(self, "is_testing", self.environment == Environment.TESTING)
    
    def validate(self) -> list[str]:
        """Validate configuration and return list of errors."""
        errors = []
        
        if self.is_production:
            if not self.secret_key:
                errors.append("SECRET_KEY is required in production")
            if len(self.secret_key) < 32:
                errors.append("SECRET_KEY must be at least 32 characters in production")
            if self.debug:
                errors.append("DEBUG must be false in production")
            if not self.database.url.startswith(("postgresql://", "mysql://", "mariadb://")):
                errors.append("Production database must use PostgreSQL or MySQL")
            if self.database.echo:
                errors.append("Database echo must be false in production")
            if self.cors.allow_credentials and "*" in self.cors.allowed_origins:
                errors.append("CORS allow_credentials cannot be true with wildcard origins")
        
        if not self.secret_key and not self.is_testing:
            errors.append("SECRET_KEY is required")
        
        if self.database.pool_size < 1:
            errors.append("Database pool_size must be at least 1")
        if self.database.pool_timeout < 1:
            errors.append("Database pool_timeout must be at least 1")
        if self.file_upload.max_file_size < 1:
            errors.append("File upload max size must be at least 1 byte")
        
        return errors


def load_config() -> AppConfig:
    """Load configuration from environment variables."""
    env = Environment(os.getenv("MFD_ENV", "development"))
    
    # Parse boolean values
    debug = os.getenv("MFD_DEBUG", "false").lower() == "true" if not os.getenv("MFD_DEBUG") else os.getenv("MFD_DEBUG").lower() == "true"
    
    config = AppConfig(
        environment=env,
        debug=debug,
        secret_key=os.getenv("MFD_SECRET_KEY", ""),
        api_key_prefix=os.getenv("MFD_API_KEY_PREFIX", "mfd_"),
        api_key_length=int(os.getenv("MFD_API_KEY_LENGTH", "32")),
        import_locked=os.getenv("IMPORT_LOCKED", "true").lower() == "true",
        
        database=DatabaseConfig(
            url=os.getenv("MFD_DATABASE_URL", f"sqlite:///{DATABASE_PATH.as_posix()}"),
            pool_size=int(os.getenv("MFD_DB_POOL_SIZE", "5")),
            max_overflow=int(os.getenv("MFD_DB_MAX_OVERFLOW", "10")),
            pool_timeout=int(os.getenv("MFD_DB_POOL_TIMEOUT", "30")),
            pool_recycle=int(os.getenv("MFD_DB_POOL_RECYCLE", "1800")),
            pool_pre_ping=os.getenv("MFD_DB_POOL_PRE_PING", "true").lower() == "true",
            echo=os.getenv("MFD_DB_ECHO", "false").lower() == "true",
        ),
        
        redis=RedisConfig(
            url=os.getenv("REDIS_URL"),
            max_connections=int(os.getenv("REDIS_MAX_CONNECTIONS", "10")),
            socket_timeout=int(os.getenv("REDIS_SOCKET_TIMEOUT", "5")),
            socket_connect_timeout=int(os.getenv("REDIS_SOCKET_CONNECT_TIMEOUT", "5")),
            decode_responses=True,
        ),
        
        cors=CorsConfig(
            allowed_origins=[
                item.strip() for item in os.getenv("MFD_ALLOWED_ORIGINS", "").split(",") 
                if item.strip()
            ] or [
                "http://localhost:3000",
                "http://127.0.0.1:3000",
                "http://localhost:3001",
                "http://127.0.0.1:3001",
            ],
            allow_credentials=os.getenv("MFD_CORS_ALLOW_CREDENTIALS", "false").lower() == "true",
        ),
        
        rate_limit=RateLimitConfig(
            requests_per_minute=int(os.getenv("RATE_LIMIT_RPM", "30")),
            requests_per_hour=int(os.getenv("RATE_LIMIT_RPH", "500")),
            admin_requests_per_minute=int(os.getenv("RATE_LIMIT_ADMIN_RPM", "120")),
            admin_requests_per_hour=int(os.getenv("RATE_LIMIT_ADMIN_RPH", "2000")),
            redis_url=os.getenv("REDIS_URL"),
        ),
        
        logging=LoggingConfig(
            level=os.getenv("LOG_LEVEL", "INFO"),
            format=os.getenv("LOG_FORMAT", "json"),
            include_request_id=os.getenv("LOG_INCLUDE_REQUEST_ID", "true").lower() == "true",
            include_user_id=os.getenv("LOG_INCLUDE_USER_ID", "true").lower() == "true",
            mask_sensitive=os.getenv("LOG_MASK_SENSITIVE", "true").lower() == "true",
            log_file=os.getenv("LOG_FILE"),
            max_bytes=int(os.getenv("LOG_MAX_BYTES", "10485760")),
            backup_count=int(os.getenv("LOG_BACKUP_COUNT", "5")),
        ),
        
        file_upload=FileUploadConfig(
            max_file_size=int(os.getenv("MAX_FILE_SIZE", str(25 * 1024 * 1024))),
            upload_chunk_size=int(os.getenv("UPLOAD_CHUNK_SIZE", str(1024 * 1024))),
            allowed_extensions=tuple(
                ext.strip() for ext in os.getenv("ALLOWED_EXTENSIONS", ".xlsx,.csv").split(",")
            ),
            temp_dir=os.getenv("UPLOAD_TEMP_DIR"),
        ),
        
        health=HealthConfig(
            database_timeout=int(os.getenv("HEALTH_DB_TIMEOUT", "5")),
            redis_timeout=int(os.getenv("HEALTH_REDIS_TIMEOUT", "3")),
            liveness_path=os.getenv("HEALTH_LIVENESS_PATH", "/healthz"),
            readiness_path=os.getenv("HEALTH_READINESS_PATH", "/readyz"),
            startup_path=os.getenv("HEALTH_STARTUP_PATH", "/startupz"),
        ),
    )
    
    return config


# Global config instance
_config: Optional[AppConfig] = None


def get_config() -> AppConfig:
    """Get the global configuration instance."""
    global _config
    if _config is None:
        _config = load_config()
    return _config


def set_config(config: AppConfig) -> None:
    """Set the global configuration instance (for testing)."""
    global _config
    _config = config