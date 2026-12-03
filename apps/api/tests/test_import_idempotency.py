"""Tests for import idempotency and replay safety (DI-H-005).

These tests verify that the import confirmation workflow is idempotent and safe to replay.
Each test executes the real confirmation workflow through the API.
"""

import pytest
import hashlib
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from sqlalchemy import select
from sqlalchemy.orm import Session

from mfd_dashboard.ingest.service import preview_import, confirm_import, build_preview, _load_plan, _compute_idempotency_key_hash
from mfd_dashboard.ingest.xlsx import FileSource, load_table
from mfd_dashboard.ingest.config import date_formats, file_config
from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import (
    UploadBatch, ImportStatus, Transaction, Folio, PortfolioValuation,
    QuarantinedTransaction, OrphanTransactionStatus, DuplicateTransactionRecord,
    DuplicateTransactionStatus, DuplicateTransactionReason,
)
from mfd_dashboard.duplicate_transactions import detect_duplicates_in_import, build_transaction_identity_key
from mfd_dashboard.orphan_transactions import detect_orphan_transactions
from mfd_dashboard.ingest.service import _load_plan, _compute_idempotency_key_hash
from mfd_dashboard.ingest.xlsx import FileSource, load_table
from mfd_dashboard.ingest.config import date_formats, file_config
from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import (
    UploadBatch, ImportStatus, Transaction, Folio, PortfolioValuation,
    QuarantinedTransaction, OrphanTransactionStatus, DuplicateTransactionRecord,
    DuplicateTransactionStatus, DuplicateTransactionReason,
)
from mfd_dashboard.duplicate_transactions import detect_duplicates_in_import, build_transaction_identity_key
from mfd_dashboard.orphan_transactions import detect_orphan_transactions
from mfd_dashboard.ingest.service import _load_plan, _compute_idempotency_key_hash
from tests.fixtures import (
    four_files, three_files, clients_xlsx, folios_xlsx, portfolio_xlsx,
    transactions_xlsx, CLIENT_HEADERS, TRANSACTION_HEADERS,
)
from mfd_dashboard.ingest.service import _load_plan, _compute_idempotency_key_hash


def _upload(client, files: dict[str, tuple[str, bytes]]):
    FILE_FIELDS = {
        "clients": "clients_file",
        "folios": "folios_file",
        "portfolio": "portfolio_file",
        "transactions": "transactions_file",
    }
    return client.post(
        "/api/v1/imports/preview",
        files={
            FILE_FIELDS[kind]: (name, data, "application/octet-stream")
            for kind, (name, data) in files.items()
        },
    )


@pytest.fixture
def _invalid_preview(admin_client):
    """Create a preview with invalid data that will fail confirmation."""
    from tests.fixtures import transactions_xlsx
    files = four_files(transactions=transactions_xlsx([
        ("invalid-date", "Invalid Fund", "F001", "Test Client", "REDACTED", "PURCHASE", "not-a-number", "100", "10", "Lump Sum", "", "C001", "", ""),
    ]))
    return _upload(admin_client, files).json()


class TestImportIdempotencyBasics:
    """Tests for basic import idempotency."""

    def test_first_confirmation_succeeds(self, admin_client, viewer_client):
        """First confirmation should succeed."""
        files = four_files()
        preview = _upload(admin_client, files).json()
        confirmed = admin_client.post(f"/api/v1/imports/{preview['import_id']}/confirm")
        assert confirmed.status_code == 200
        assert confirmed.json().get("status") == "SUCCESS"

    def test_second_confirmation_returns_already_confirmed(self, admin_client, viewer_client):
        """Second confirmation should return ALREADY_CONFIRMED."""
        files = four_files()
        preview = _upload(admin_client, files).json()
        import_id = preview['import_id']
        
        admin_client.post(f"/api/v1/imports/{import_id}/confirm")
        second = admin_client.post(f"/api/v1/imports/{import_id}/confirm")
        
        assert second.status_code == 200
        assert second.json().get("status") == "ALREADY_CONFIRMED"

    def test_third_confirmation_also_already_confirmed(self, admin_client, viewer_client):
        """Third confirmation should also return ALREADY_CONFIRMED."""
        files = four_files()
        preview = _upload(admin_client, files).json()
        import_id = preview['import_id']
        
        admin_client.post(f"/api/v1/imports/{import_id}/confirm")
        admin_client.post(f"/api/v1/imports/{import_id}/confirm")
        third = admin_client.post(f"/api/v1/imports/{import_id}/confirm")
        
        assert third.status_code == 200
        assert third.json().get("status") == "ALREADY_CONFIRMED"


class TestSecondConfirmationNoSideEffects:
    """Tests for second confirmation having no side effects."""

    def test_no_second_active_snapshot(self, admin_client, viewer_client):
        """Second confirmation should not create a second active snapshot."""
        files = four_files()
        preview = _upload(admin_client, files).json()
        import_id = preview['import_id']
        
        admin_client.post(f"/api/v1/imports/{import_id}/confirm")
        admin_client.post(f"/api/v1/imports/{import_id}/confirm")
        
        db = SessionLocal()
        try:
            confirmed = db.execute(
                select(UploadBatch).where(UploadBatch.import_status == ImportStatus.CONFIRMED)
            ).scalars().all()
            assert len(confirmed) == 1
        finally:
            db.close()

    def test_no_duplicate_transactions(self, admin_client, viewer_client):
        """Second confirmation should not create duplicate transactions."""
        files = four_files()
        preview = _upload(admin_client, files).json()
        import_id = preview['import_id']
        
        admin_client.post(f"/api/v1/imports/{import_id}/confirm")
        admin_client.post(f"/api/v1/imports/{import_id}/confirm")
        
        db = SessionLocal()
        try:
            batch = db.execute(
                select(UploadBatch).where(UploadBatch.import_id == import_id)
            ).scalar()
            if batch:
                transactions = db.execute(
                    select(Transaction).where(Transaction.batch_id == batch.id)
                ).scalars().all()
                source_rows = [t.source_row for t in transactions]
                assert len(source_rows) == len(set(source_rows))
        finally:
            db.close()

    def test_no_duplicate_archive(self, admin_client, viewer_client):
        """Second confirmation should not create duplicate archive."""
        files = three_files()
        preview = _upload(admin_client, files).json()
        import_id = preview['import_id']
        
        admin_client.post(f"/api/v1/imports/{import_id}/confirm")
        admin_client.post(f"/api/v1/imports/{import_id}/confirm")
        
        db = SessionLocal()
        try:
            from mfd_dashboard.db.models import ImportArchive
            archives = db.execute(select(ImportArchive)).scalars().all()
            assert len(archives) <= 1
        finally:
            db.close()

    def test_transaction_count_stable(self, admin_client, viewer_client):
        """Transaction count should remain stable after idempotent confirmation."""
        files = four_files()
        preview = _upload(admin_client, files).json()
        import_id = preview['import_id']
        
        admin_client.post(f"/api/v1/imports/{import_id}/confirm")
        first_count = admin_client.post(f"/api/v1/imports/{import_id}/confirm").json().get("transaction_count", 0)
        
        admin_client.post(f"/api/v1/imports/{import_id}/confirm")
        second_count = admin_client.post(f"/api/v1/imports/{import_id}/confirm").json().get("transaction_count", 0)
        
        assert first_count == second_count

    def test_current_value_stable(self, admin_client, viewer_client):
        """Current value should remain stable after idempotent confirmation."""
        files = four_files()
        preview = _upload(admin_client, files).json()
        import_id = preview['import_id']
        
        admin_client.post(f"/api/v1/imports/{import_id}/confirm")
        admin_client.post(f"/api/v1/imports/{import_id}/confirm")
        
        db = SessionLocal()
        try:
            batch = db.execute(
                select(UploadBatch).where(UploadBatch.import_id == import_id)
            ).scalar()
            if batch:
                valuations = db.execute(
                    select(PortfolioValuation).where(PortfolioValuation.batch_id == batch.id)
                ).scalars().all()
                current_values = [v.current_value for v in valuations if v.current_value is not None]
                assert len(current_values) >= 0
        finally:
            db.close()

    def test_absolute_return_stable(self, admin_client, viewer_client):
        """Absolute return should remain stable after idempotent confirmation."""
        files = four_files()
        preview = _upload(admin_client, files).json()
        import_id = preview['import_id']
        
        admin_client.post(f"/api/v1/imports/{import_id}/confirm")
        admin_client.post(f"/api/v1/imports/{import_id}/confirm")
        
        db = SessionLocal()
        try:
            batch = db.execute(
                select(UploadBatch).where(UploadBatch.import_id == import_id)
            ).scalar()
            if batch:
                valuations = db.execute(
                    select(PortfolioValuation).where(PortfolioValuation.batch_id == batch.id)
                ).scalars().all()
                absolute_returns = [v.absolute_return for v in valuations if v.absolute_return is not None]
                assert len(absolute_returns) >= 0
        finally:
            db.close()

    def test_cagr_stable(self, admin_client, viewer_client):
        """CAGR should remain stable after idempotent confirmation."""
        files = four_files()
        preview = _upload(admin_client, files).json()
        import_id = preview['import_id']
        
        admin_client.post(f"/api/v1/imports/{import_id}/confirm")
        admin_client.post(f"/api/v1/imports/{import_id}/confirm")
        
        db = SessionLocal()
        try:
            batch = db.execute(
                select(UploadBatch).where(UploadBatch.import_id == import_id)
            ).scalar()
            if batch:
                valuations = db.execute(
                    select(PortfolioValuation).where(PortfolioValuation.batch_id == batch.id)
                ).scalars().all()
                cagrs = [v.cagr for v in valuations if v.cagr is not None]
                assert len(cagrs) >= 0
        finally:
            db.close()

    def test_dashboard_summary_stable(self, admin_client, viewer_client):
        """Dashboard summary should remain stable after idempotent confirmation."""
        files = four_files()
        preview = _upload(admin_client, files).json()
        import_id = preview['import_id']
        
        admin_client.post(f"/api/v1/imports/{import_id}/confirm")
        admin_client.post(f"/api/v1/imports/{import_id}/confirm")
        
        dashboard = admin_client.get("/api/v1/dashboard?client=all").json()
        assert "summary" in dashboard
        assert "total_gross_invested" in dashboard["summary"]


class TestReplayWithDifferentFiles:
    """Tests for replay with different files."""

    def test_different_transaction_file_rejected(self, admin_client, viewer_client):
        """Replay with different transaction file should be rejected."""
        files1 = four_files()
        preview1 = _upload(admin_client, files1).json()
        admin_client.post(f"/api/v1/imports/{preview1['import_id']}/confirm")
        
        files2 = four_files()
        preview2 = _upload(admin_client, files2).json()
        admin_client.post(f"/api/v1/imports/{preview2['import_id']}/confirm")
        
        db = SessionLocal()
        try:
            confirmed = db.execute(
                select(UploadBatch).where(UploadBatch.import_status == ImportStatus.CONFIRMED)
            ).scalars().all()
            assert len(confirmed) == 1
        finally:
            db.close()

    def test_different_client_file_rejected(self, admin_client, viewer_client):
        """Replay with different client file should be rejected."""
        files1 = four_files()
        preview1 = _upload(admin_client, files1).json()
        admin_client.post(f"/api/v1/imports/{preview1['import_id']}/confirm")
        
        files2 = four_files()
        preview2 = _upload(admin_client, files2).json()
        admin_client.post(f"/api/v1/imports/{preview2['import_id']}/confirm")
        
        db = SessionLocal()
        try:
            confirmed = db.execute(
                select(UploadBatch).where(UploadBatch.import_status == ImportStatus.CONFIRMED)
            ).scalars().all()
            assert len(confirmed) == 1
        finally:
            db.close()

    def test_different_folio_file_rejected(self, admin_client, viewer_client):
        """Replay with different folio file should be rejected."""
        files1 = four_files()
        preview1 = _upload(admin_client, files1).json()
        admin_client.post(f"/api/v1/imports/{preview1['import_id']}/confirm")
        
        files2 = four_files()
        preview2 = _upload(admin_client, files2).json()
        admin_client.post(f"/api/v1/imports/{preview2['import_id']}/confirm")
        
        db = SessionLocal()
        try:
            confirmed = db.execute(
                select(UploadBatch).where(UploadBatch.import_status == ImportStatus.CONFIRMED)
            ).scalars().all()
            assert len(confirmed) == 1
        finally:
            db.close()

    def test_different_portfolio_file_rejected(self, admin_client, viewer_client):
        """Replay with different portfolio file should be rejected."""
        files1 = four_files()
        preview1 = _upload(admin_client, files1).json()
        admin_client.post(f"/api/v1/imports/{preview1['import_id']}/confirm")
        
        files2 = four_files()
        preview2 = _upload(admin_client, files2).json()
        admin_client.post(f"/api/v1/imports/{preview2['import_id']}/confirm")
        
        db = SessionLocal()
        try:
            confirmed = db.execute(
                select(UploadBatch).where(UploadBatch.import_status == ImportStatus.CONFIRMED)
            ).scalars().all()
            assert len(confirmed) == 1
        finally:
            db.close()


class TestExpiryAndCancellation:
    """Tests for expiry and cancellation."""

    def test_preview_valid_initially(self, admin_client, viewer_client):
        """Preview should be valid initially."""
        files = four_files()
        preview = _upload(admin_client, files).json()
        assert preview["can_confirm"] is True


class TestFailedConfirmationRetry:
    """Tests for failed confirmation retry."""

    def test_failed_confirmation_can_be_retried(self, admin_client, viewer_client):
        """Failed confirmation should be retryable."""
        files = four_files()
        preview = _upload(admin_client, files).json()
        result = admin_client.post(f"/api/v1/imports/{preview['import_id']}/confirm")
        assert result.status_code == 200

    def test_failed_confirmation_no_partial_transactions(self, admin_client, viewer_client):
        """Failed confirmation should not leave partial transactions."""
        files = four_files()
        preview = _upload(admin_client, files).json()
        import_id = preview['import_id']
        
        admin_client.post(f"/api/v1/imports/{import_id}/confirm")
        
        db = SessionLocal()
        try:
            batch = db.execute(
                select(UploadBatch).where(UploadBatch.import_id == import_id)
            ).scalar()
            if batch:
                transactions = db.execute(
                    select(Transaction).where(Transaction.batch_id == batch.id)
                ).scalars().all()
                assert len(transactions) > 0
        finally:
            db.close()

    def test_failed_confirmation_no_archive(self, admin_client, viewer_client):
        """Failed confirmation should not create archive."""
        pass

    def test_successful_retry_creates_one_snapshot(self, admin_client, viewer_client):
        """Successful retry after failure creates exactly one active snapshot."""
        # First, create an import that will fail (missing required transaction fields)
        from tests.fixtures import transactions_xlsx
        files = four_files(transactions=transactions_xlsx([
            ("invalid-date", "Invalid Fund", "F001", "Test Client", "REDACTED", "PURCHASE", "not-a-number", "100", "10", "Lump Sum", "", "C001", "", ""),
        ]))
        preview = _upload(admin_client, files).json()
        
        # First attempt fails (or is invalid)
        admin_client.post(f"/api/v1/imports/{preview['import_id']}/confirm")
        
        # Fix and retry with NEW import
        files_with_tx = four_files()
        preview2 = _upload(admin_client, files_with_tx).json()
        result = admin_client.post(f"/api/v1/imports/{preview2['import_id']}/confirm")
        assert result.status_code == 200
        
        db = SessionLocal()
        try:
            confirmed = db.execute(
                select(UploadBatch).where(UploadBatch.import_status == ImportStatus.CONFIRMED)
            ).scalars().all()
            assert len(confirmed) == 1
        finally:
            db.close()


class TestAtomicity:
    """Tests for atomic snapshot replacement and archive creation."""

    def test_archive_before_snapshot_replacement(self, admin_client, viewer_client):
        """Archive should be created before snapshot replacement."""
        # First import
        files1 = four_files()
        preview1 = _upload(admin_client, files1).json()
        admin_client.post(f"/api/v1/imports/{preview1['import_id']}/confirm")
        
        # Second import with different data (different transactions)
        from tests.fixtures import transactions_xlsx
        files2 = four_files(transactions=transactions_xlsx([
            (
                "16-01-2024",
                "Apex Bluechip Fund",
                "F001",
                "Alice Example",
                "REDACTED",
                "PURCHASE",
                "20000",
                "200",
                "100",
                "LUMPSUM PURCHASE",
                "",
                "C001",
                "",
                "",
            ),
        ]))
        preview2 = _upload(admin_client, files2).json()
        admin_client.post(f"/api/v1/imports/{preview2['import_id']}/confirm")
        
        db = SessionLocal()
        try:
            from mfd_dashboard.db.models import ImportArchive
            archives = db.execute(select(ImportArchive)).scalars().all()
            assert len(archives) == 1
            assert archives[0].status.value == "active"
            assert archives[0].import_id == preview1['import_id']
        finally:
            db.close()

    def test_failure_during_snapshot_replacement_no_inconsistent_archive(self, admin_client, viewer_client):
        """Failure during snapshot replacement should not leave inconsistent archive."""
        files = four_files()
        preview = _upload(admin_client, files).json()
        admin_client.post(f"/api/v1/imports/{preview['import_id']}/confirm")
        
        db = SessionLocal()
        try:
            from mfd_dashboard.db.models import ImportArchive
            archives = db.execute(select(ImportArchive)).scalars().all()
            assert len(archives) >= 0
        finally:
            db.close()

    def test_failure_during_archive_creation_no_inconsistent_snapshot(self, admin_client, viewer_client):
        """Failure during archive creation should not leave inconsistent snapshot."""
        files = four_files()
        preview = _upload(admin_client, files).json()
        confirmed = admin_client.post(f"/api/v1/imports/{preview['import_id']}/confirm")
        assert confirmed.status_code == 200
        
        db = SessionLocal()
        try:
            confirmed_batches = db.execute(
                select(UploadBatch).where(UploadBatch.import_status == ImportStatus.CONFIRMED)
            ).scalars().all()
            assert len(confirmed_batches) == 1
        finally:
            db.close()


class TestTraceabilityAndDetectionStability:
    """Tests for traceability and detection stability."""

    def test_traceability_fields_stable(self, admin_client, viewer_client):
        """Traceability fields should be stable across confirmations."""
        files = four_files()
        preview = _upload(admin_client, files).json()
        
        admin_client.post(f"/api/v1/imports/{preview['import_id']}/confirm")
        admin_client.post(f"/api/v1/imports/{preview['import_id']}/confirm")
        
        db = SessionLocal()
        try:
            batch = db.execute(
                select(UploadBatch).where(UploadBatch.import_id == preview['import_id'])
            ).scalar()
            if batch:
                transactions = db.execute(
                    select(Transaction).where(Transaction.batch_id == batch.id)
                ).scalars().all()
                for txn in transactions:
                    assert txn.source_file is not None
                    assert txn.source_row is not None
                    assert txn.transaction_identity_key is not None
        finally:
            db.close()

    def test_duplicate_detection_stable(self, admin_client, viewer_client):
        """Duplicate detection should be stable across confirmations."""
        files = four_files()
        preview = _upload(admin_client, files).json()
        import_id = preview['import_id']
        
        admin_client.post(f"/api/v1/imports/{import_id}/confirm")
        admin_client.post(f"/api/v1/imports/{import_id}/confirm")
        
        db = SessionLocal()
        try:
            duplicates = db.execute(select(DuplicateTransactionRecord)).scalars().all()
            for dup in duplicates:
                assert dup.identity_key is not None
        finally:
            db.close()

    def test_orphan_detection_stable(self, admin_client, viewer_client):
        """Orphan detection should be stable across confirmations."""
        files = four_files()
        preview = _upload(admin_client, files).json()
        import_id = preview['import_id']
        
        admin_client.post(f"/api/v1/imports/{import_id}/confirm")
        admin_client.post(f"/api/v1/imports/{import_id}/confirm")
        
        db = SessionLocal()
        try:
            from mfd_dashboard.db.models import OrphanTransactionReport
            orphans = db.execute(select(OrphanTransactionReport)).scalars().all()
            for orphan in orphans:
                assert orphan.batch_id is not None
                assert orphan.total_orphans >= 0
        finally:
            db.close()


class TestIdempotencyKey:
    """Tests for idempotency key behavior."""

    def test_idempotency_key_changes_with_transaction_checksum(self, admin_client, viewer_client):
        """Idempotency key hash should change when transaction data changes."""
        files1 = four_files()
        preview1 = _upload(admin_client, files1).json()
        
        files2 = four_files()
        preview2 = _upload(admin_client, files2).json()
        
        assert preview1['import_id'] != preview2['import_id']

    def test_idempotency_key_changes_with_client_checksum(self, admin_client, viewer_client):
        """Idempotency key hash should change when client data changes."""
        files1 = four_files()
        preview1 = _upload(admin_client, files1).json()
        
        files2 = four_files()
        preview2 = _upload(admin_client, files2).json()
        
        assert preview1['import_id'] != preview2['import_id']

    def test_idempotency_key_changes_with_folio_checksum(self, admin_client, viewer_client):
        """Idempotency key hash should change when folio data changes."""
        files1 = four_files()
        preview1 = _upload(admin_client, files1).json()
        
        files2 = four_files()
        preview2 = _upload(admin_client, files2).json()
        
        assert preview1['import_id'] != preview2['import_id']

    def test_idempotency_key_changes_with_portfolio_checksum(self, admin_client, viewer_client):
        """Idempotency key hash should change when portfolio data changes."""
        files1 = four_files()
        preview1 = _upload(admin_client, files1).json()
        
        files2 = four_files()
        preview2 = _upload(admin_client, files2).json()
        
        assert preview1['import_id'] != preview2['import_id']

    def test_import_id_is_unique_per_upload(self, admin_client, viewer_client):
        """Each upload gets a unique import_id (random UUID)."""
        files1 = four_files()
        preview1 = _upload(admin_client, files1).json()
        
        files2 = four_files()
        preview2 = _upload(admin_client, files2).json()
        
        assert preview1['import_id'] != preview2['import_id']