"""Authentication and authorization for the MFD dashboard API.

Uses API key based authentication with role-based access control.
All mutating endpoints require admin role; read endpoints require viewer role or above.
"""

from __future__ import annotations

import secrets
from datetime import datetime, timezone
from typing import Annotated, Optional

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from mfd_dashboard.db.models import User, APIKey
from mfd_dashboard.db.session import get_db
from mfd_dashboard.core.settings import APP_NAME
from mfd_dashboard.password_security import (
    hash_password,
    verify_password as verify_password_hash,
    HashVerificationResult,
    needs_migration,
    record_auth_failure,
    record_auth_success,
    is_account_locked,
    constant_time_compare,
)


# =============================================================================
# Schemas
# =============================================================================

class TokenData(BaseModel):
    """Decoded token data."""
    user_id: int
    username: str
    role: str
    source: str  # "api_key" or "session"


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=80)
    email: str = Field(pattern=r"^[^@]+@[^@]+\.[^@]+$")
    full_name: str | None = Field(default=None, max_length=220)
    role: str = Field(default="viewer", pattern="^(viewer|admin)$")
    password: str = Field(min_length=12, max_length=128)


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    full_name: str | None
    role: str
    is_active: bool
    created_at: datetime
    last_login_at: datetime | None

    class Config:
        from_attributes = True


class APIKeyCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    role: str = Field(default="viewer", pattern="^(viewer|admin)$")
    expires_in_days: int | None = Field(default=None, ge=1, le=3650)


class APIKeyResponse(BaseModel):
    id: int
    name: str
    key_prefix: str
    role: str
    is_active: bool
    expires_at: datetime | None
    created_at: datetime
    last_used_at: datetime | None
    # raw_key is only returned on creation
    raw_key: str | None = None

    class Config:
        from_attributes = True


# =============================================================================
# Authentication Dependencies
# =============================================================================

API_KEY_HEADER = APIKeyHeader(name="X-API-Key", auto_error=False)


async def get_current_user(
    request: Request,
    api_key: str | None = Depends(API_KEY_HEADER),
    db: Session = Depends(get_db),
) -> User:
    """Get the current authenticated user from API key or session."""
    
    # Try API key authentication
    if api_key:
        user = await _authenticate_api_key(api_key, db)
        if user:
            request.state.auth_source = "api_key"
            request.state.user = user
            return user
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired API key",
            headers={"WWW-Authenticate": "ApiKey"},
        )

    # Try session authentication (for browser clients)
    session_user = await _authenticate_session(request, db)
    if session_user:
        request.state.auth_source = "session"
        request.state.user = session_user
        return session_user

    # No authentication found
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentication required. Provide X-API-Key header or valid session.",
        headers={"WWW-Authenticate": "ApiKey"},
    )


async def _authenticate_api_key(api_key: str, db: Session) -> User | None:
    """Authenticate using API key."""
    key_hash = APIKey.hash_key(api_key)
    key_prefix = api_key[:12]

    api_key_obj = db.scalar(
        select(APIKey).where(
            APIKey.key_hash == key_hash,
            APIKey.key_prefix == key_prefix,
            APIKey.is_active == True,
        )
    )

    if not api_key_obj:
        return None

    # Check expiration
    if api_key_obj.expires_at and api_key_obj.expires_at < datetime.now(timezone.utc):
        return None

    # Check user is active
    if not api_key_obj.user.is_active:
        return None

    # Update last used timestamp
    api_key_obj.last_used_at = datetime.now(timezone.utc)
    api_key_obj.user.last_login_at = datetime.now(timezone.utc)
    db.commit()

    return api_key_obj.user


async def _authenticate_session(request: Request, db: Session) -> User | None:
    """Authenticate using session cookie (for browser clients)."""
    # For now, session auth is not implemented.
    # This is a placeholder for future session-based auth.
    return None


def require_role(required_role: str):
    """Dependency that requires a minimum role."""
    def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if not current_user.has_role(required_role):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Required role: {required_role}. Your role: {current_user.role}",
            )
        return current_user
    return role_checker


# Pre-defined role dependencies
require_admin = require_role("admin")
require_viewer = require_role("viewer")


# =============================================================================
# Utility Functions
# =============================================================================

def create_initial_admin(
    db: Session,
    username: str,
    email: str,
    password: str,
    full_name: str | None = None,
) -> User:
    """Create the initial admin user. Only works if no admin exists."""
    existing_admin = db.scalar(select(User).where(User.role == "admin"))
    if existing_admin:
        raise ValueError("Admin user already exists")

    # Validate password strength
    from mfd_dashboard.password_security import validate_password_strength
    validation = validate_password_strength(password)
    if not validation.is_valid:
        raise ValueError(f"Password does not meet requirements: {', '.join(validation.errors)}")

    # Hash password with Argon2id
    password_hash = hash_password(password)

    admin = User(
        username=username,
        email=email,
        full_name=full_name,
        role="admin",
        password_hash=password_hash,
        is_active=True,
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    return admin


def create_api_key_for_user(
    db: Session,
    user: User,
    name: str,
    role: str = "viewer",
    expires_in_days: int | None = None,
) -> tuple[APIKey, str]:
    """Create an API key for a user. Returns (api_key_obj, raw_key)."""
    raw_key, key_hash, key_prefix = APIKey.generate_key()

    expires_at = None
    if expires_in_days:
        from datetime import timedelta
        expires_at = datetime.now(timezone.utc) + timedelta(days=expires_in_days)

    api_key = APIKey(
        user_id=user.id,
        name=name,
        key_hash=key_hash,
        key_prefix=key_prefix,
        role=role,
        expires_at=expires_at,
    )
    db.add(api_key)
    db.commit()
    db.refresh(api_key)
    return api_key, raw_key


def verify_user_password(password: str, password_hash: str) -> bool:
    """Verify a user password against its hash using Argon2id with migration support.
    
    Supports migration from legacy SHA-256 hashes to Argon2id.
    """
    result = verify_password_hash(password, password_hash)
    if result.verified and result.needs_rehash:
        # In a real implementation, you would update the stored hash here
        # This is typically done during login after successful verification
        pass
    return result.verified