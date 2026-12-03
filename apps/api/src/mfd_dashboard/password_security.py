"""Password security utilities for secure password hashing and verification.

This module provides:
1. Argon2id password hashing (preferred) with bcrypt fallback
2. Constant-time password verification
3. Secure migration from legacy SHA-256 hashes
4. Password strength validation
5. Rate-limited authentication attempts tracking
"""

from __future__ import annotations

import hashlib
import re
import time
from dataclasses import dataclass
from typing import Optional

from passlib.hash import argon2, bcrypt
from passlib.pwd import genphrase

# Constants for password hashing
ARGON2_TIME_COST = 3
ARGON2_MEMORY_COST = 65536  # 64 MB
ARGON2_PARALLELISM = 4
ARGON2_HASH_LEN = 32

BCRYPT_ROUNDS = 12

# Password policy
MIN_PASSWORD_LENGTH = 12
MAX_PASSWORD_LENGTH = 128
REQUIRE_UPPERCASE = True
REQUIRE_LOWERCASE = True
REQUIRE_DIGITS = True
REQUIRE_SPECIAL = True

# Legacy SHA-256 identification pattern (64 hex chars)
LEGACY_SHA256_PATTERN = re.compile(r'^[a-f0-9]{64}$')

# Argon2 hash pattern (starts with $argon2)
ARGON2_PATTERN = re.compile(r'^\$argon2')

# Bcrypt hash pattern (starts with $2b$, $2a$, $2y$)
BCRYPT_PATTERN = re.compile(r'^\$2[aby]\$')


@dataclass
class PasswordValidationResult:
    """Result of password validation."""
    is_valid: bool
    errors: list[str]


@dataclass
class HashVerificationResult:
    """Result of hash verification."""
    verified: bool
    needs_rehash: bool
    new_hash: Optional[str] = None


def validate_password_strength(password: str) -> PasswordValidationResult:
    """Validate password meets minimum security requirements.
    
    Args:
        password: The password to validate
        
    Returns:
        PasswordValidationResult with validation status and any errors
    """
    errors = []
    
    if len(password) < MIN_PASSWORD_LENGTH:
        errors.append(f"Password must be at least {MIN_PASSWORD_LENGTH} characters")
    
    if len(password) > MAX_PASSWORD_LENGTH:
        errors.append(f"Password must not exceed {MAX_PASSWORD_LENGTH} characters")
    
    if REQUIRE_UPPERCASE and not re.search(r'[A-Z]', password):
        errors.append("Password must contain at least one uppercase letter")
    
    if REQUIRE_LOWERCASE and not re.search(r'[a-z]', password):
        errors.append("Password must contain at least one lowercase letter")
    
    if REQUIRE_DIGITS and not re.search(r'\d', password):
        errors.append("Password must contain at least one digit")
    
    if REQUIRE_SPECIAL and not re.search(r'[!@#$%^&*()_+\-=\[\]{};\':",./<>?\\|`~]', password):
        errors.append("Password must contain at least one special character")
    
    # Check for common weak patterns
    if re.search(r'(.)\1{2,}', password):
        errors.append("Password contains repeating characters")
    
    # Check for sequential characters
    if _has_sequential_chars(password):
        errors.append("Password contains sequential characters")
    
    return PasswordValidationResult(
        is_valid=len(errors) == 0,
        errors=errors
    )


def _has_sequential_chars(password: str) -> bool:
    """Check for sequential characters (abc, 123, etc.)."""
    for i in range(len(password) - 2):
        a, b, c = password[i], password[i+1], password[i+2]
        if (ord(b) == ord(a) + 1 and ord(c) == ord(b) + 1) or \
           (ord(b) == ord(a) - 1 and ord(c) == ord(b) - 1):
            return True
    return False


def identify_hash_algorithm(hash_value: str) -> str:
    """Identify the hashing algorithm used for a hash.
    
    Args:
        hash_value: The hash string to identify
        
    Returns:
        One of: 'argon2', 'bcrypt', 'sha256', 'unknown'
    """
    if ARGON2_PATTERN.match(hash_value):
        return 'argon2'
    if BCRYPT_PATTERN.match(hash_value):
        return 'bcrypt'
    if LEGACY_SHA256_PATTERN.match(hash_value):
        return 'sha256'
    return 'unknown'


def hash_password(password: str) -> str:
    """Hash a password using Argon2id (preferred).
    
    Args:
        password: The plaintext password to hash
        
    Returns:
        Argon2id hash string with algorithm identifier, salt, and parameters
    """
    # Use passlib's argon2id with secure defaults
    # Argon2id is the recommended variant (resistant to side-channel attacks)
    return argon2.using(
        time_cost=ARGON2_TIME_COST,
        memory_cost=ARGON2_MEMORY_COST,
        parallelism=ARGON2_PARALLELISM,
        hash_len=ARGON2_HASH_LEN,
        salt_size=16
    ).hash(password)


def hash_password_bcrypt(password: str) -> str:
    """Hash a password using bcrypt (fallback if Argon2 unavailable).
    
    Args:
        password: The plaintext password to hash
        
    Returns:
        Bcrypt hash string with algorithm identifier, salt, and cost factor
    """
    return bcrypt.using(rounds=BCRYPT_ROUNDS).hash(password)


def verify_password(password: str, password_hash: str) -> HashVerificationResult:
    """Verify a password against its hash with secure migration support.
    
    This function:
    1. Identifies the hash algorithm
    2. Verifies the password using constant-time comparison
    3. If legacy SHA-256 hash is verified, returns new Argon2id hash for migration
    4. If hash needs rehashing (e.g., bcrypt rounds increased), returns new hash
    
    Args:
        password: The plaintext password to verify
        password_hash: The stored password hash
        
    Returns:
        HashVerificationResult with verification status and optional new hash
    """
    algorithm = identify_hash_algorithm(password_hash)
    
    try:
        if algorithm == 'argon2':
            # Verify with Argon2id
            verified = argon2.verify(password, password_hash)
            if not verified:
                return HashVerificationResult(verified=False, needs_rehash=False)
            
            # Check if hash needs rehashing (e.g., parameters changed)
            # passlib handles this automatically, but we can check
            needs_rehash = _needs_rehash_argon2(password_hash)
            return HashVerificationResult(
                verified=True,
                needs_rehash=needs_rehash,
                new_hash=hash_password(password) if needs_rehash else None
            )
            
        elif algorithm == 'bcrypt':
            # Verify with bcrypt
            verified = bcrypt.verify(password, password_hash)
            if not verified:
                return HashVerificationResult(verified=False, needs_rehash=False)
            
            # Check if bcrypt rounds need updating
            needs_rehash = _needs_rehash_bcrypt(password_hash)
            return HashVerificationResult(
                verified=True,
                needs_rehash=needs_rehash,
                new_hash=hash_password(password) if needs_rehash else None
            )
            
        elif algorithm == 'sha256':
            # Legacy SHA-256 hash - verify and migrate to Argon2id
            # Constant-time comparison for legacy hash
            expected_hash = hashlib.sha256(password.encode()).hexdigest()
            # Use passlib's constant-time comparison
            from passlib.utils import consteq
            verified = consteq(expected_hash, password_hash)
            
            if not verified:
                return HashVerificationResult(verified=False, needs_rehash=False)
            
            # Legacy hash verified - create new Argon2id hash for migration
            new_hash = hash_password(password)
            return HashVerificationResult(
                verified=True,
                needs_rehash=True,
                new_hash=new_hash
            )
            
        else:
            # Unknown algorithm
            return HashVerificationResult(verified=False, needs_rehash=False)
            
    except Exception:
        # Any verification error - fail securely
        return HashVerificationResult(verified=False, needs_rehash=False)


def _needs_rehash_argon2(hash_value: str) -> bool:
    """Check if Argon2 hash needs rehashing (parameters changed)."""
    try:
        # passlib doesn't expose parameter extraction easily
        # For now, assume current parameters are correct
        # In production, you might parse the hash parameters
        return False
    except Exception:
        return True


def _needs_rehash_bcrypt(hash_value: str) -> bool:
    """Check if bcrypt hash needs rehashing (rounds changed)."""
    try:
        # Extract rounds from bcrypt hash ($2b$12$...)
        match = re.match(r'^\$2[aby]\$(\d{2})\$', hash_value)
        if match:
            rounds = int(match.group(1))
            return rounds < BCRYPT_ROUNDS
        return True
    except Exception:
        return True


def constant_time_compare(a: str, b: str) -> bool:
    """Constant-time string comparison to prevent timing attacks."""
    from passlib.utils import consteq
    return consteq(a, b)


def generate_secure_password(length: int = 16) -> str:
    """Generate a cryptographically secure random password.
    
    Args:
        length: Length of the generated password (minimum 12)
        
    Returns:
        Secure random password meeting policy requirements
    """
    import secrets
    import string
    length = max(length, MIN_PASSWORD_LENGTH)
    
    # Generate a secure random password with mixed case, digits, and special chars
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*()_+-=[]{}|;':\",./<>?\\|`~"
    while True:
        password = ''.join(secrets.choice(alphabet) for _ in range(length))
        # Ensure it meets policy
        result = validate_password_strength(password)
        if result.is_valid:
            return password


# Rate limiting for authentication attempts
class AuthRateLimiter:
    """In-memory rate limiter for authentication attempts.
    
    Tracks failed attempts per username/IP and enforces delays
    and lockouts after configurable thresholds.
    """
    
    def __init__(
        self,
        max_attempts: int = 5,
        lockout_duration: int = 900,  # 15 minutes
        window_seconds: int = 900,    # 15 minute window
    ):
        self.max_attempts = max_attempts
        self.lockout_duration = lockout_duration
        self.window_seconds = window_seconds
        self._attempts: dict[str, list[float]] = {}
        self._lockouts: dict[str, float] = {}
        self._lock = __import__('threading').Lock()
    
    def _clean_old_entries(self, key: str, now: float) -> None:
        """Remove entries older than the window."""
        if key in self._attempts:
            cutoff = now - self.window_seconds
            self._attempts[key] = [ts for ts in self._attempts[key] if ts > cutoff]
            if not self._attempts[key]:
                del self._attempts[key]
    
    def is_locked(self, identifier: str) -> tuple[bool, int]:
        """Check if identifier is currently locked out.
        
        Returns:
            (is_locked, seconds_remaining)
        """
        now = time.time()
        if identifier in self._lockouts:
            if now < self._lockouts[identifier]:
                return True, int(self._lockouts[identifier] - now)
            else:
                # Lockout expired
                del self._lockouts[identifier]
        return False, 0
    
    def record_failure(self, identifier: str) -> tuple[int, int]:
        """Record a failed attempt.
        
        Returns:
            (attempts_remaining, seconds_until_lockout)
        """
        now = time.time()
        with self._lock:
            self._clean_old_entries(identifier, now)
            
            # Check if already locked
            locked, _ = self.is_locked(identifier)
            if locked:
                return 0, self.lockout_duration
            
            # Record attempt
            if identifier not in self._attempts:
                self._attempts[identifier] = []
            self._attempts[identifier].append(now)
            
            attempts = len(self._attempts[identifier])
            if attempts >= self.max_attempts:
                # Lock out
                self._lockouts[identifier] = now + self.lockout_duration
                return 0, self.lockout_duration
            
            return self.max_attempts - attempts, self.window_seconds
    
    def record_success(self, identifier: str) -> None:
        """Record a successful authentication, clearing attempts."""
        with self._lock:
            if identifier in self._attempts:
                del self._attempts[identifier]
            if identifier in self._lockouts:
                del self._lockouts[identifier]
    
    def get_attempts_remaining(self, identifier: str) -> int:
        """Get remaining attempts before lockout."""
        now = time.time()
        with self._lock:
            self._clean_old_entries(identifier, now)
            if identifier in self._lockouts:
                return 0
            attempts = len(self._attempts.get(identifier, []))
            return max(0, self.max_attempts - attempts)


# Global rate limiter instance
_auth_rate_limiter = AuthRateLimiter()


def get_auth_rate_limiter() -> AuthRateLimiter:
    """Get the global authentication rate limiter."""
    return _auth_rate_limiter


def record_auth_failure(identifier: str) -> tuple[int, int]:
    """Record an authentication failure for rate limiting.
    
    Args:
        identifier: Username, email, or IP address
        
    Returns:
        (attempts_remaining, seconds_until_lockout)
    """
    return _auth_rate_limiter.record_failure(identifier)


def record_auth_success(identifier: str) -> None:
    """Record a successful authentication, clearing rate limits."""
    _auth_rate_limiter.record_success(identifier)


def is_account_locked(identifier: str) -> tuple[bool, int]:
    """Check if an account/IP is currently locked out.
    
    Returns:
        (is_locked, seconds_remaining)
    """
    return _auth_rate_limiter.is_locked(identifier)


def get_remaining_attempts(identifier: str) -> int:
    """Get remaining login attempts before lockout."""
    return _auth_rate_limiter.get_attempts_remaining(identifier)


# Password reset token handling
def generate_password_reset_token() -> str:
    """Generate a secure password reset token.
    
    Returns:
        URL-safe token with 32 bytes of entropy
    """
    import secrets
    return secrets.token_urlsafe(32)


def hash_reset_token(token: str) -> str:
    """Hash a password reset token for storage.
    
    Args:
        token: The raw reset token
        
    Returns:
        SHA-256 hash of the token (acceptable for one-time tokens)
    """
    return hashlib.sha256(token.encode()).hexdigest()


# Password migration utilities
def migrate_legacy_hash(user_id: int, password: str, old_hash: str) -> str:
    """Migrate a user's legacy SHA-256 hash to Argon2id.
    
    This should be called after successful verification of a legacy hash.
    
    Args:
        user_id: The user's ID
        password: The verified plaintext password
        old_hash: The old SHA-256 hash
        
    Returns:
        New Argon2id hash
    """
    return hash_password(password)


def needs_migration(password_hash: str) -> bool:
    """Check if a password hash needs migration to a stronger algorithm.
    
    Args:
        password_hash: The stored password hash
        
    Returns:
        True if hash should be migrated
    """
    algorithm = identify_hash_algorithm(password_hash)
    return algorithm in ('sha256',) or \
           (algorithm == 'bcrypt' and _needs_rehash_bcrypt(password_hash))


def constant_time_compare(a: str, b: str) -> bool:
    """Constant-time string comparison to prevent timing attacks."""
    from passlib.utils import consteq
    return consteq(a, b)


# Export all public functions
__all__ = [
    # Hashing
    'hash_password',
    'hash_password_bcrypt',
    'verify_password',
    'identify_hash_algorithm',
    
    # Validation
    'validate_password_strength',
    'generate_secure_password',
    
    # Rate limiting
    'AuthRateLimiter',
    'get_auth_rate_limiter',
    'record_auth_failure',
    'record_auth_success',
    'is_account_locked',
    'get_remaining_attempts',
    
    # Password reset
    'generate_password_reset_token',
    'hash_reset_token',
    
    # Migration
    'migrate_legacy_hash',
    'needs_migration',
    
    # Data classes
    'PasswordValidationResult',
    'HashVerificationResult',
    
    # Utilities
    'constant_time_compare',
    
    # Constants
    'ARGON2_TIME_COST',
    'ARGON2_MEMORY_COST',
    'ARGON2_PARALLELISM',
    'ARGON2_HASH_LEN',
    'BCRYPT_ROUNDS',
    'MIN_PASSWORD_LENGTH',
    'MAX_PASSWORD_LENGTH',
]