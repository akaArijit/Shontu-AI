"""Tests for IMPORT_LOCKED configuration behavior."""

from __future__ import annotations

import pytest
from sqlalchemy import select

from mfd_dashboard.db.models import UploadBatch, Client, Folio
from .fixtures import four_files as four_files_fn


def test_confirm_returns_403_when_import_locked(locked_import_client):
    """When IMPORT_LOCKED=true, confirm endpoint returns 403."""
    # First create a preview
    files = four_files_fn()
    preview_response = locked_import_client.post(
        "/api/v1/imports/preview",
        files={
            "clients_file": ("clients.xlsx", files["clients"][1], "application/octet-stream"),
            "folios_file": ("folios.xlsx", files["folios"][1], "application/octet-stream"),
            "portfolio_file": ("portfolio.xlsx", files["portfolio"][1], "application/octet-stream"),
            "transactions_file": ("transactions.xlsx", files["transactions"][1], "application/octet-stream"),
        },
    )
    assert preview_response.status_code == 200
    import_id = preview_response.json()["import_id"]

    # Try to confirm - should return 403
    confirm_response = locked_import_client.post(f"/api/v1/imports/{import_id}/confirm")
    assert confirm_response.status_code == 403
    assert "locked for import" in confirm_response.json()["detail"].lower()
    assert "demo data endpoint" in confirm_response.json()["detail"].lower()


def test_confirm_writes_nothing_when_import_locked(locked_import_client, shared_db_session):
    """When IMPORT_LOCKED=true, confirm writes nothing to database."""
    # Create a preview
    files = four_files_fn()
    preview_response = locked_import_client.post(
        "/api/v1/imports/preview",
        files={
            "clients_file": ("clients.xlsx", files["clients"][1], "application/octet-stream"),
            "folios_file": ("folios.xlsx", files["folios"][1], "application/octet-stream"),
            "portfolio_file": ("portfolio.xlsx", files["portfolio"][1], "application/octet-stream"),
            "transactions_file": ("transactions.xlsx", files["transactions"][1], "application/octet-stream"),
        },
    )
    assert preview_response.status_code == 200
    import_id = preview_response.json()["import_id"]

    # Try to confirm
    locked_import_client.post(f"/api/v1/imports/{import_id}/confirm")

    # Verify nothing was written to database
    batches = shared_db_session.execute(select(UploadBatch)).scalars().all()
    assert len(batches) == 0, "No batches should be created when import is locked"

    clients = shared_db_session.execute(select(Client)).scalars().all()
    assert len(clients) == 0, "No clients should be created when import is locked"

    folios = shared_db_session.execute(select(Folio)).scalars().all()
    assert len(folios) == 0, "No folios should be created when import is locked"


def test_preview_writes_nothing_to_database(admin_client, shared_db_session):
    """Preview endpoint should not write to database regardless of lock status."""
    # Verify database is empty before
    batches_before = shared_db_session.execute(select(UploadBatch)).scalars().all()
    assert len(batches_before) == 0

    # Create a preview
    files = four_files_fn()
    preview_response = admin_client.post(
        "/api/v1/imports/preview",
        files={
            "clients_file": ("clients.xlsx", files["clients"][1], "application/octet-stream"),
            "folios_file": ("folios.xlsx", files["folios"][1], "application/octet-stream"),
            "portfolio_file": ("portfolio.xlsx", files["portfolio"][1], "application/octet-stream"),
            "transactions_file": ("transactions.xlsx", files["transactions"][1], "application/octet-stream"),
        },
    )
    assert preview_response.status_code == 200
    assert preview_response.json()["can_confirm"] is True

    # Verify database is still empty after preview
    batches_after = shared_db_session.execute(select(UploadBatch)).scalars().all()
    assert len(batches_after) == 0, "Preview should not write to database"

    clients = shared_db_session.execute(select(Client)).scalars().all()
    assert len(clients) == 0, "Preview should not write clients to database"

    folios = shared_db_session.execute(select(Folio)).scalars().all()
    assert len(folios) == 0, "Preview should not write folios to database"


def test_preview_creates_preview_file(admin_client):
    """Preview should create a preview JSON file in the previews directory."""
    from mfd_dashboard.core.paths import PREVIEWS_DIR

    # Clean up any existing preview files
    for path in PREVIEWS_DIR.glob("*.json"):
        path.unlink()

    files = four_files_fn()
    preview_response = admin_client.post(
        "/api/v1/imports/preview",
        files={
            "clients_file": ("clients.xlsx", files["clients"][1], "application/octet-stream"),
            "folios_file": ("folios.xlsx", files["folios"][1], "application/octet-stream"),
            "portfolio_file": ("portfolio.xlsx", files["portfolio"][1], "application/octet-stream"),
            "transactions_file": ("transactions.xlsx", files["transactions"][1], "application/octet-stream"),
        },
    )
    assert preview_response.status_code == 200
    import_id = preview_response.json()["import_id"]

    # Preview file should exist
    preview_file = PREVIEWS_DIR / f"{import_id}.json"
    assert preview_file.exists(), "Preview file should be created"

    # Verify it contains the full plan
    import json
    plan = json.loads(preview_file.read_text())
    assert "clients" in plan
    assert "folios" in plan
    assert "valuations" in plan or "portfolio" in plan or "portfolio_rows" in plan
    assert "transactions" in plan
    assert plan["import_id"] == import_id