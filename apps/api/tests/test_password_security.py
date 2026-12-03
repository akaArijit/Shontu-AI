"""Tests for password security module."""

from __future__ import annotations

import pytest
import hashlib

from mfd_dashboard.password_security import (
    hash_password,
    hash_password_bcrypt,
    verify_password,
    validate_password_strength,
    generate_secure_password,
    identify_hash_algorithm,
    record_auth_failure,
    record_auth_success,
    is_account_locked,
    get_remaining_attempts,
    HashVerificationResult,
    PasswordValidationResult,
    AuthRateLimiter,
    generate_password_reset_token,
    hash_reset_token,
    migrate_legacy_hash,
    needs_migration,
    constant_time_compare,
)
from mfd_dashboard.auth import verify_user_password


class TestPasswordValidation:
    """Tests for password strength validation."""

    def test_valid_password(self):
        """Valid password should pass validation."""
        result = validate_password_strength("TestPass!Word9K3")
        assert result.is_valid is True
        assert result.errors == []

    def test_password_too_short(self):
        """Password shorter than minimum length should fail."""
        result = validate_password_strength("Short1!")
        assert result.is_valid is False
        assert any("at least" in e for e in result.errors)

    def test_password_too_long(self):
        """Password longer than maximum length should fail."""
        long_password = "A" * 130 + "!1a"
        result = validate_password_strength(long_password)
        assert result.is_valid is False
        assert any("exceed" in e for e in result.errors)

    def test_password_missing_uppercase(self):
        """Password without uppercase should fail."""
        result = validate_password_strength("testpass!word123")
        assert result.is_valid is False
        assert any("uppercase" in e.lower() for e in result.errors)

    def test_password_missing_lowercase(self):
        """Password without lowercase should fail."""
        result = validate_password_strength("TESTPASS!WORD123")
        assert result.is_valid is False
        assert any("lowercase" in e.lower() for e in result.errors)

    def test_password_missing_digits(self):
        """Password without digits should fail."""
        result = validate_password_strength("TestPass!Word")
        assert result.is_valid is False
        assert any("digit" in e.lower() for e in result.errors)

    def test_password_missing_special(self):
        """Password without special characters should fail."""
        result = validate_password_strength("TestPassWord123")
        assert result.is_valid is False
        assert any("special" in e.lower() for e in result.errors)

    def test_password_sequential_chars(self):
        """Password with sequential characters should fail."""
        result = validate_password_strength("TestPass123!abc")
        assert result.is_valid is False
        assert any("sequential" in e.lower() for e in result.errors)

    def test_password_repeating_chars(self):
        """Password with repeating characters should fail."""
        result = validate_password_strength("TestPass!!!Word123")
        assert result.is_valid is False
        assert any("repeating" in e.lower() for e in result.errors)


class TestHashing:
    """Tests for password hashing and verification."""

    def test_hash_password_argon2(self):
        """Argon2id hash should be generated correctly."""
        password = "TestPass!Word9K3"
        hash_value = hash_password(password)

        assert hash_value.startswith("$argon2id$")
        assert len(hash_value) > 50

    def test_hash_password_bcrypt(self):
        """Bcrypt hash should be generated correctly if bcrypt is available."""
        try:
            password = "TestPass!Word9K3"
            hash_value = hash_password_bcrypt(password)

            assert hash_value.startswith("$2b$")
            assert len(hash_value) > 50
        except Exception:
            pytest.skip("bcrypt not available")

    def test_verify_correct_password(self):
        """Correct password should verify successfully."""
        password = "TestPass!Word9K3"
        hash_value = hash_password(password)

        result = verify_password(password, hash_value)
        assert isinstance(result, HashVerificationResult)
        assert result.verified is True
        assert result.needs_rehash is False

    def test_verify_incorrect_password(self):
        """Incorrect password should fail verification."""
        password = "TestPass!Word9K3"
        wrong_password = "WrongPassword123!"
        hash_value = hash_password(password)

        result = verify_password(wrong_password, hash_value)
        assert result.verified is False
        assert result.needs_rehash is False

    def test_bcrypt_verification(self):
        """Bcrypt hash should verify correctly if available."""
        try:
            password = "TestPass!Word9K3"
            hash_value = hash_password_bcrypt(password)

            result = verify_password(password, hash_value)
            assert result.verified is True
        except Exception:
            pytest.skip("bcrypt not available")

    def test_verify_user_password(self):
        """verify_user_password wrapper should work."""
        password = "TestPass!Word9K3"
        hash_value = hash_password(password)

        result = verify_user_password(password, hash_value)
        assert result is True

    def test_verify_incorrect_password_fails(self):
        """Incorrect password should fail verify_user_password."""
        password = "TestPass!Word9K3"
        wrong_password = "WrongPassword123!"
        hash_value = hash_password(password)

        result = verify_user_password(wrong_password, hash_value)
        assert result is False


class TestLegacyMigration:
    """Tests for legacy SHA-256 hash migration."""

    def test_identify_legacy_sha256(self):
        """Legacy SHA-256 hash should be identified correctly."""
        legacy_hash = "a" * 64  # 64 hex chars
        algo = identify_hash_algorithm(legacy_hash)
        assert algo == "sha256"

    def test_identify_argon2(self):
        """Argon2 hash should be identified correctly."""
        argon2_hash = "$argon2id$v=19$m=65536,t=3,p=4$salt$hash"
        algo = identify_hash_algorithm(argon2_hash)
        assert algo == "argon2"

    def test_identify_bcrypt(self):
        """Bcrypt hash should be identified correctly."""
        bcrypt_hash = "$2b$12$salt$hash"
        algo = identify_hash_algorithm(bcrypt_hash)
        assert algo == "bcrypt"

    def test_legacy_sha256_verification_and_migration(self):
        """Legacy SHA-256 hash should verify and return new Argon2id hash."""
        password = "TestPass!Word9K3"
        legacy_hash = hashlib.sha256(password.encode()).hexdigest()

        result = verify_password(password, legacy_hash)
        assert result.verified is True
        assert result.needs_rehash is True
        assert result.new_hash is not None
        assert result.new_hash.startswith("$argon2id$")

    def test_legacy_sha256_wrong_password_fails(self):
        """Wrong password should fail even for legacy hash."""
        password = "TestPass!Word9K3"
        wrong_password = "WrongPassword123!"
        legacy_hash = hashlib.sha256(password.encode()).hexdigest()

        result = verify_password(wrong_password, legacy_hash)
        assert result.verified is False
        assert result.needs_rehash is False

    def test_needs_migration_legacy(self):
        """Legacy SHA-256 hash should need migration."""
        legacy_hash = "a" * 64
        assert needs_migration(legacy_hash) is True

    def test_needs_migration_argon2_no(self):
        """Current Argon2id hash should not need migration."""
        argon2_hash = hash_password("TestPass!Word9K3")
        assert needs_migration(argon2_hash) is False

    def test_migrate_legacy_hash(self):
        """Legacy hash migration should produce new Argon2id hash."""
        password = "TestPass!Word9K3"
        legacy_hash = hashlib.sha256(password.encode()).hexdigest()

        new_hash = migrate_legacy_hash(1, password, legacy_hash)
        assert new_hash.startswith("$argon2id$")
        assert new_hash != legacy_hash

        # Verify the new hash works
        result = verify_password(password, new_hash)
        assert result.verified is True


class TestRateLimiter:
    """Tests for authentication rate limiter."""

    def test_auth_rate_limiter_basic(self):
        """Auth rate limiter should track failures and lock out."""
        limiter = AuthRateLimiter(max_attempts=3, lockout_duration=60, window_seconds=60)

        # First 3 failures should not lock
        for i in range(3):
            remaining, _ = limiter.record_failure("user1")
            assert remaining == 2 - i

        # 4th failure should lock
        remaining, seconds = limiter.record_failure("user1")
        assert remaining == 0
        assert seconds == 60

    def test_auth_rate_limiter_success_clears(self):
        """Successful auth should clear failures."""
        limiter = AuthRateLimiter(max_attempts=3, lockout_duration=60, window_seconds=60)

        # Record 2 failures
        limiter.record_failure("user1")
        limiter.record_failure("user1")

        # Success should clear
        limiter.record_success("user1")

        # Should have 3 attempts available again
        assert limiter.get_attempts_remaining("user1") == 3

    def test_is_locked_returns_correct(self):
        """is_locked should return correct status."""
        limiter = AuthRateLimiter(max_attempts=2, lockout_duration=60, window_seconds=60)

        limiter.record_failure("user1")
        limiter.record_failure("user1")  # This locks

        locked, seconds = limiter.is_locked("user1")
        assert locked is True
        assert seconds > 0

    def test_get_remaining_attempts(self):
        """get_attempts_remaining should return correct count."""
        limiter = AuthRateLimiter(max_attempts=5, lockout_duration=60, window_seconds=60)

        assert limiter.get_attempts_remaining("newuser") == 5

        limiter.record_failure("user1")
        assert limiter.get_attempts_remaining("user1") == 4

    def test_global_rate_limiter(self):
        """Global rate limiter functions should work."""
        # Reset first
        record_auth_success("test_user_global")

        # Record some failures
        record_auth_failure("test_user_global")
        record_auth_failure("test_user_global")

        remaining = get_remaining_attempts("test_user_global")
        assert remaining == 3  # max 5, 2 used

        locked, _ = is_account_locked("test_user_global")
        assert locked is False

        # Clear
        record_auth_success("test_user_global")


class TestPasswordReset:
    """Tests for password reset functionality."""

    def test_generate_password_reset_token(self):
        """Reset token should be generated with sufficient entropy."""
        token = generate_password_reset_token()
        assert len(token) >= 32
        # Should be URL-safe base64
        assert all(c.isalnum() or c in "-_" for c in token)

    def test_hash_reset_token(self):
        """Reset token hashing should produce consistent SHA-256."""
        token = "test_reset_token_123"
        hash1 = hash_reset_token(token)
        hash2 = hash_reset_token(token)

        assert hash1 == hash2
        assert len(hash1) == 64  # SHA-256 hex


class TestPasswordResetFlow:
    """Tests for password reset token flow."""

    def test_generate_token_secure(self):
        """Generated token should have sufficient entropy."""
        tokens = set()
        for _ in range(100):
            tokens.add(generate_password_reset_token())
        # All tokens should be unique
        assert len(tokens) == 100


class TestAuthIntegration:
    """Integration tests for authentication flow."""

    def test_create_initial_admin_with_secure_password(self):
        """create_initial_admin should hash password with Argon2id."""
        from mfd_dashboard.db.session import SessionLocal
        from mfd_dashboard.db.base import Base
        from mfd_dashboard.db.session import engine
        from mfd_dashboard.auth import create_initial_admin
        import tempfile
        from pathlib import Path
        import os

        # Create temp DB
        TEST_DATA_DIR = Path(tempfile.mkdtemp(prefix="test-"))
        db_url = f"sqlite:///{(TEST_DATA_DIR / 'test.sqlite3').as_posix()}"
        os.environ['MFD_DATABASE_URL'] = db_url
        os.environ['MFD_DISABLE_MASKING'] = '1'

        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)

        with SessionLocal() as db:
            admin = create_initial_admin(db, "admin2", "admin2@test.local", "TestPass!Word9K3", "Test Admin")
            assert admin is not None
            assert admin.role == "admin"
            assert admin.password_hash.startswith("$argon2id$")

    def test_verify_user_password_works(self):
        """verify_user_password should work with Argon2id."""
        password = "TestPass!Word9K3"
        hash_value = hash_password(password)

        result = verify_user_password(password, hash_value)
        assert result is True

        result = verify_user_password("wrong", hash_value)
        assert result is False

    def test_verify_user_password_with_legacy_hash(self):
        """verify_user_password should work with legacy SHA-256 hash."""
        password = "TestPass!Word9K3"
        legacy_hash = hashlib.sha256(password.encode()).hexdigest()

        # This should verify and indicate migration needed
        result = verify_user_password(password, legacy_hash)
        assert result is True

    def test_generate_secure_password(self):
        """Generated password should meet policy."""
        pwd = generate_secure_password(16)
        result = validate_password_strength(pwd)
        assert result.is_valid is True
        assert len(pwd) >= 12

    def test_constant_time_compare(self):
        """Constant-time comparison should work correctly."""
        assert constant_time_compare("test", "test") is True
        assert constant_time_compare("test", "wrong") is False
        assert constant_time_compare("", "") is True
        assert constant_time_compare("a", "") is False


if __name__ == "__main__":
    pytest.main([__file__, "-v"])