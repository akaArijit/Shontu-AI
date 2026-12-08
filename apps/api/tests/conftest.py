"""Test configuration and local-only test database."""

from __future__ import annotations

import os
import tempfile
from pathlib import Path
from contextlib import contextmanager

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session


PROJECT_ROOT = Path(__file__).resolve().parents[3]
TEST_DATA_DIR = Path(tempfile.mkdtemp(prefix="mfd-dashboard-tests-"))

os.environ["MFD_PROJECT_ROOT"] = str(PROJECT_ROOT)
os.environ["MFD_CONFIG_DIR"] = str(PROJECT_ROOT / "config")
os.environ["MFD_SAMPLES_DIR"] = str(TEST_DATA_DIR / "samples")
os.environ["MFD_DATA_DIR"] = str(TEST_DATA_DIR)
os.environ["MFD_DATABASE_URL"] = (
    f"sqlite:///{(TEST_DATA_DIR / 'test.sqlite3').as_posix()}"
)
# Disable masking in test environment so tests can use real values
os.environ["MFD_DISABLE_MASKING"] = "1"
# Enable import for tests that need it (default unlocked for test environment)
os.environ["IMPORT_LOCKED"] = "false"

from mfd_dashboard.auth import create_api_key_for_user, create_initial_admin  # noqa: E402
from mfd_dashboard.password_security import hash_password  # noqa: E402
from mfd_dashboard.core.paths import PREVIEWS_DIR  # noqa: E402
from mfd_dashboard.db.base import Base  # noqa: E402
from mfd_dashboard.db.session import SessionLocal, engine, get_db  # noqa: E402
from mfd_dashboard.main import create_app  # noqa: E402


# Create a single shared app instance for all tests
_test_app = create_app()


@contextmanager
def _test_db_session():
    """Create a test database session that can be shared between test setup and API calls."""
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


@pytest.fixture(autouse=True)
def reset_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)
    for path in PREVIEWS_DIR.glob("*.json"):
        path.unlink()
    # Create initial admin user
    with SessionLocal() as db:
        create_initial_admin(db, "admin", "admin@test.local", "TestPass!Word9K3", "Test Admin")
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def db_session():
    """Provide a database session for tests that need direct DB access."""
    with SessionLocal() as db:
        yield db


@pytest.fixture
def shared_db_session():
    """
    Provide a shared database session that is used by both test setup and API calls.
    This overrides the get_db dependency on the shared test app to use a single session.
    """
    db = SessionLocal()
    
    def override_get_db():
        try:
            yield db
        finally:
            pass  # Don't close here, we'll close in the finally block
    
    _test_app.dependency_overrides[get_db] = override_get_db
    
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        _test_app.dependency_overrides.clear()
        db.close()


@pytest.fixture
def client():
    """Unauthenticated client."""
    with TestClient(_test_app) as test_client:
        yield test_client


@pytest.fixture
def admin_api_key():
    """Create an admin API key for testing."""
    with SessionLocal() as db:
        admin = db.query(__import__('mfd_dashboard.db.models', fromlist=['User']).User).filter(
            __import__('mfd_dashboard.db.models', fromlist=['User']).User.username == "admin"
        ).first()
        api_key, raw_key = create_api_key_for_user(db, admin, "test-admin-key", "admin")
    return raw_key


@pytest.fixture
def admin_client(admin_api_key, shared_db_session):
    """Authenticated admin client with API key."""
    with TestClient(_test_app) as test_client:
        test_client.headers.update({"X-API-Key": admin_api_key})
        yield test_client


@pytest.fixture
def viewer_api_key():
    """Create a viewer API key for testing."""
    with SessionLocal() as db:
        from mfd_dashboard.db.models import User
        viewer = User(
            username="viewer",
            email="viewer@test.local",
            full_name="Test Viewer",
            role="viewer",
            password_hash=hash_password("TestPass!Word123"),
            is_active=True,
        )
        db.add(viewer)
        db.commit()
        db.refresh(viewer)
        api_key, raw_key = create_api_key_for_user(db, viewer, "test-viewer-key", "viewer")
    return raw_key


@pytest.fixture
def viewer_client(viewer_api_key):
    """Authenticated viewer client with API key."""
    with TestClient(_test_app) as test_client:
        test_client.headers.update({"X-API-Key": viewer_api_key})
        yield test_client


@pytest.fixture
def locked_import_client(admin_api_key):
    """Client with import locked - for testing 403 behavior."""
    import os
    # Create a new app with import locked
    os.environ["IMPORT_LOCKED"] = "true"
    from mfd_dashboard.core.config import set_config, load_config
    set_config(load_config())
    
    from mfd_dashboard.main import create_app
    locked_app = create_app()
    
    with TestClient(locked_app) as test_client:
        test_client.headers.update({"X-API-Key": admin_api_key})
        yield test_client
    
    # Restore unlocked config
    os.environ["IMPORT_LOCKED"] = "false"
    from mfd_dashboard.core.config import set_config, load_config
    set_config(load_config())