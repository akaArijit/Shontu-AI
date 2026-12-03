"""Request validation utilities for API endpoints."""

from __future__ import annotations

import re
import uuid
from datetime import date, datetime
from typing import Any

from fastapi import HTTPException, UploadFile
from pydantic import BaseModel, Field, field_validator


class ValidationError(Exception):
    """Custom validation error with field-level details."""
    
    def __init__(self, errors: list[dict[str, str]]):
        self.errors = errors
        super().__init__(self._format_message())
    
    def _format_message(self) -> str:
        if len(self.errors) == 1:
            return self.errors[0]["message"]
        return f"Validation failed: {len(self.errors)} error(s)"


def validate_uuid(value: str, field_name: str = "id") -> uuid.UUID:
    """Validate and parse a UUID string."""
    try:
        return uuid.UUID(value)
    except (ValueError, AttributeError):
        raise ValidationError([{
            "field": field_name,
            "message": f"Invalid UUID format: '{value}'",
            "code": "INVALID_UUID",
        }])


def validate_date(value: str, field_name: str = "date") -> date:
    """Validate and parse a date string (ISO format YYYY-MM-DD)."""
    if not value:
        raise ValidationError([{
            "field": field_name,
            "message": f"{field_name} is required",
            "code": "REQUIRED",
        }])
    
    # Try ISO format first
    try:
        return datetime.fromisoformat(value).date()
    except ValueError:
        pass
    
    # Try common formats
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%m/%d/%Y"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    
    raise ValidationError([{
        "field": field_name,
        "message": f"Invalid date format: '{value}'. Use YYYY-MM-DD.",
        "code": "INVALID_DATE",
    }])


def validate_datetime(value: str, field_name: str = "datetime") -> datetime:
    """Validate and parse a datetime string (ISO format)."""
    if not value:
        raise ValidationError([{
            "field": field_name,
            "message": f"{field_name} is required",
            "code": "REQUIRED",
        }])
    
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        raise ValidationError([{
            "field": field_name,
            "message": f"Invalid datetime format: '{value}'. Use ISO 8601 format.",
            "code": "INVALID_DATETIME",
        }])


def validate_pagination(limit: int | None, offset: int | None) -> tuple[int, int]:
    """Validate and normalize pagination parameters."""
    # Defaults
    DEFAULT_LIMIT = 50
    MAX_LIMIT = 200
    
    if limit is None:
        limit = DEFAULT_LIMIT
    if offset is None:
        offset = 0
    
    errors = []
    if limit < 1:
        errors.append({
            "field": "limit",
            "message": "limit must be at least 1",
            "code": "INVALID_LIMIT",
        })
    if limit > MAX_LIMIT:
        errors.append({
            "field": "limit",
            "message": f"limit cannot exceed {MAX_LIMIT}",
            "code": "LIMIT_EXCEEDED",
        })
    if offset < 0:
        errors.append({
            "field": "offset",
            "message": "offset must be non-negative",
            "code": "INVALID_OFFSET",
        })
    
    if errors:
        raise ValidationError(errors)
    
    return limit, offset


def validate_enum(value: str | None, allowed: list[str], field_name: str = "value") -> str:
    """Validate that a value is one of the allowed enum values."""
    if value is None:
        raise ValidationError([{
            "field": field_name,
            "message": f"{field_name} is required",
            "code": "REQUIRED",
        }])
    
    if value not in allowed:
        raise ValidationError([{
            "field": field_name,
            "message": f"Invalid {field_name}: '{value}'. Allowed values: {', '.join(allowed)}",
            "code": "INVALID_ENUM",
        }])
    
    return value


def validate_file_type(file: UploadFile, allowed_types: list[str], field_name: str = "file") -> str:
    """Validate uploaded file type."""
    if not file or not file.filename:
        raise ValidationError([{
            "field": field_name,
            "message": f"{field_name} is required",
            "code": "REQUIRED",
        }])
    
    # Get file extension (lowercase)
    suffix = ""
    if "." in file.filename:
        suffix = file.filename.lower().split(".")[-1]
    # Add dot prefix for comparison
    suffix_with_dot = f".{suffix}" if suffix else ""
    
    # Normalize allowed types to lowercase with dot prefix
    normalized_allowed = [t.lower() if t.startswith(".") else f".{t.lower()}" for t in allowed_types]
    
    if suffix_with_dot not in normalized_allowed:
        raise ValidationError([{
            "field": field_name,
            "message": f"Invalid file type: '{suffix_with_dot}'. Allowed types: {', '.join(allowed_types)}",
            "code": "INVALID_FILE_TYPE",
        }])
    
    return suffix


def validate_file_size(file: UploadFile, max_size_mb: int = 25, field_name: str = "file") -> int:
    """Validate uploaded file size (approximate check via Content-Length header)."""
    content_length = file.headers.get("content-length")
    if content_length:
        size_bytes = int(content_length)
        max_bytes = max_size_mb * 1024 * 1024
        if size_bytes > max_bytes:
            raise ValidationError([{
                "field": field_name,
                "message": f"File size ({size_bytes / 1024 / 1024:.1f} MB) exceeds maximum of {max_size_mb} MB",
                "code": "FILE_TOO_LARGE",
            }])
    return max_size_mb


def validate_json_structure(
    data: Any, 
    required_fields: list[str] | None = None, 
    allowed_fields: list[str] | None = None,
    field_name: str = "body"
) -> dict:
    """Validate that JSON body is a dict with required fields and no unexpected fields."""
    if not isinstance(data, dict):
        raise ValidationError([{
            "field": field_name,
            "message": "Request body must be a JSON object",
            "code": "INVALID_JSON",
        }])
    
    errors = []
    
    # Check required fields
    if required_fields:
        for field in required_fields:
            if field not in data:
                errors.append({
                    "field": field,
                    "message": f"Required field '{field}' is missing",
                    "code": "MISSING_FIELD",
                })
    
    # Check for unexpected fields
    if allowed_fields is not None:
        for field in data:
            if field not in allowed_fields:
                errors.append({
                    "field": field,
                    "message": f"Unexpected field '{field}'",
                    "code": "UNEXPECTED_FIELD",
                })
    
    if errors:
        raise ValidationError(errors)
    
    return data


# Pydantic models for structured validation

class DateRangeQuery(BaseModel):
    """Query parameters for date range filtering."""
    from_date: str | None = Field(None, description="Start date (YYYY-MM-DD)")
    to_date: str | None = Field(None, description="End date (YYYY-MM-DD)")
    
    @field_validator("from_date", "to_date", mode="before")
    @classmethod
    def parse_date(cls, v: str | None) -> str | None:
        if v is None:
            return None
        # Validate format
        try:
            datetime.fromisoformat(v).date()
            return v
        except ValueError:
            raise ValueError(f"Invalid date format: '{v}'. Use YYYY-MM-DD.")


class PaginationQuery(BaseModel):
    """Query parameters for pagination."""
    limit: int = Field(50, ge=1, le=200, description="Maximum number of results")
    offset: int = Field(0, ge=0, description="Number of results to skip")


class FilterQuery(BaseModel):
    """Base class for filter queries with common validation."""
    pass


def validate_request_body(
    body: dict,
    required_fields: list[str] | None = None,
    allowed_fields: list[str] | None = None,
    field_name: str = "body",
) -> dict:
    """
    Validate request body structure.
    
    - Must be a dict
    - Must contain required fields
    - Must not contain unexpected fields (if allowed_fields specified)
    """
    if not isinstance(body, dict):
        raise ValidationError([{
            "field": field_name,
            "message": "Request body must be a JSON object",
            "code": "INVALID_JSON",
        }])
    
    errors = []
    
    # Check required fields
    if required_fields:
        for field in required_fields:
            if field not in body:
                errors.append({
                    "field": field,
                    "message": f"Required field '{field}' is missing",
                    "code": "MISSING_FIELD",
                })
    
    # Check for unexpected fields
    if allowed_fields is not None:
        for field in body:
            if field not in allowed_fields:
                errors.append({
                    "field": field,
                    "message": f"Unexpected field '{field}'",
                    "code": "UNEXPECTED_FIELD",
                })
    
    if errors:
        raise ValidationError(errors)
    
    return body


# Sanitization utilities

def sanitize_string(value: str, max_length: int = 1000) -> str:
    """Sanitize string input - remove control characters, limit length."""
    if not isinstance(value, str):
        return str(value)
    
    # Remove control characters except newlines and tabs
    sanitized = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', value)
    
    # Limit length
    if len(sanitized) > max_length:
        sanitized = sanitized[:max_length]
    
    return sanitized.strip()


def mask_sensitive_data(data: dict, sensitive_keys: list[str] | None = None) -> dict:
    """Mask sensitive fields in a dictionary for logging."""
    if sensitive_keys is None:
        sensitive_keys = [
            "password", "token", "secret", "key", "api_key",
            "authorization", "api-key", "x-api-key", "api_key",
        ]
    
    # Patterns that should always be masked regardless of key name
    import re
    email_pattern = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b')
    card_pattern = re.compile(r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b')
    # Common ID patterns - matches client_id, client-123, folio_number, folio-123, iwell_code, iwell-123, IW123
    id_pattern = re.compile(r'\b(?:client[_-]?(?:id|\w+)|folio[_-]?(?:number|\w+)|iwell[_-]?(?:code|\w+)|IW\d+)\b', re.IGNORECASE)
    # File path patterns (Unix and Windows)
    path_pattern = re.compile(r'(?:/[a-zA-Z0-9._-]+)+|[a-zA-Z]:\\[a-zA-Z0-9._\\-]+')
    # SQL password patterns
    sql_password_pattern = re.compile(r"password\s*=\s*['\"]?[^'\"]+['\"]?", re.IGNORECASE)
    # Stack trace patterns (file paths in stack traces)
    stack_trace_pattern = re.compile(r"File\s+['\"][^'\"]+\.py['\"]")
    
    def mask_value(key: str, value: str) -> str:
        """Mask a single string value based on content patterns."""
        # Check for email
        if email_pattern.search(value):
            return "[EMAIL]"
        # Check for credit card
        if card_pattern.search(value):
            return "[CARD]"
        # Check for file paths
        if path_pattern.search(value):
            return "[PATH]"
        # Check for SQL passwords
        if sql_password_pattern.search(value):
            return re.sub(sql_password_pattern, "password=[MASKED]", value)
        # Check for stack traces
        if stack_trace_pattern.search(value):
            return "[STACK_TRACE]"
        # Check for common ID patterns in the value itself
        if id_pattern.search(value):
            return "[MASKED]"
        # Default masking for sensitive keys
        if len(value) > 8:
            return value[:4] + "..." + value[-4:]
        return "[MASKED]"
    
    masked = {}
    for key, value in data.items():
        # Check if key matches sensitive keys
        key_is_sensitive = any(sk in key.lower() for sk in sensitive_keys)
        
        if isinstance(value, str):
            if key_is_sensitive:
                masked[key] = mask_value(key, value)
            else:
                # Check for patterns in the value itself
                if email_pattern.search(value):
                    masked[key] = "[EMAIL]"
                elif card_pattern.search(value):
                    masked[key] = "[CARD]"
                elif path_pattern.search(value):
                    masked[key] = "[PATH]"
                elif sql_password_pattern.search(value):
                    masked[key] = re.sub(sql_password_pattern, "password=[MASKED]", value)
                elif stack_trace_pattern.search(value):
                    masked[key] = "[STACK_TRACE]"
                elif id_pattern.search(value):
                    masked[key] = "[MASKED]"
                else:
                    masked[key] = value
        elif isinstance(value, dict):
            masked[key] = mask_sensitive_data(value, sensitive_keys)
        elif isinstance(value, list):
            masked[key] = [
                mask_sensitive_data(item, sensitive_keys) if isinstance(item, dict) else item
                for item in value
            ]
        else:
            masked[key] = value
    return masked


# Error response helpers

def format_validation_error(errors: list[dict[str, str]]) -> dict:
    """Format validation errors for HTTP 422 response."""
    return {
        "error": "ValidationError",
        "message": "Request validation failed",
        "details": errors,
    }


def format_error_response(
    error_code: str,
    message: str,
    details: list[dict] | None = None,
    status_code: int = 400,
) -> dict:
    """Format a standard error response."""
    response = {
        "error": error_code,
        "message": message,
    }
    if details:
        response["details"] = details
    return response