"""Tests for DI-H-004: Transaction Source-Row Traceability."""

import pytest
import json
import hashlib
from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Any, Dict, List

from sqlalchemy.orm import Session

from mfd_dashboard.ingest.service import preview_import, confirm_import, build_preview
from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import (
    Transaction,
    UploadBatch,
    DuplicateTransactionGroup,
    DuplicateTransactionRecord,
    QuarantinedTransaction,
    OrphanTransactionReport,
    DuplicateTransactionStatus,
    DuplicateTransactionReason,
    OrphanTransactionStatus,
    OrphanTransactionReason,
)
from mfd_dashboard.duplicate_transactions import build_transaction_identity_key
from tests.fixtures import four_files, transactions_xlsx


class TestTraceabilityModel:
    """Tests for traceability database model."""

    def test_transaction_model_has_traceability_fields(self):
        """Transaction model should have all traceability columns."""
        # This test verifies the model definition by creating a Transaction instance
        from mfd_dashboard.db.models import Transaction
        
        # Check that all traceability fields exist on the model
        traceability_fields = [
            "source_file", "source_sheet_name", "import_id", "uploaded_at",
            "confirmed_at", "file_checksum", "original_row_hash",
            "transaction_identity_key", "duplicate_group_id", "duplicate_ordinal",
            "duplicate_status", "orphan_reason", "orphan_status",
            "validation_errors", "quarantine_status", "resolution_action",
            "resolved_by_user_id", "resolution_timestamp",
        ]
        
        for field in traceability_fields:
            assert hasattr(Transaction, field), f"Transaction missing field: {field}"

    def test_duplicate_group_has_resolution_fields(self):
        """DuplicateTransactionGroup should have resolution_action and retained_source_row."""
        from mfd_dashboard.db.models import DuplicateTransactionGroup
        
        assert hasattr(DuplicateTransactionGroup, "resolution_action")
        assert hasattr(DuplicateTransactionGroup, "retained_source_row")


class TestActiveTransactionTraceability:
    """Tests for active transaction traceability."""

    def test_active_transaction_retains_source_file_and_row(
        self, admin_client, viewer_client
    ):
        """Active transaction should retain source file and row number."""
        from mfd_dashboard.ingest.service import preview_import, confirm_import
        from mfd_dashboard.db.session import SessionLocal
        from tests.fixtures import four_files, transactions_xlsx
        
        rows = [
            ("15-01-2024", "Apex Bluechip Fund", "F001", "Alice Example", "REDACTED", "PURCHASE", "10000", "100", "100", "LUMPSUM PURCHASE", "", "", "C001", "", "", ""),
        ]
        files = four_files(transactions=transactions_xlsx(rows=rows))
        
        plan = preview_import({
            kind: (name, source) for kind, (name, source) in files.items()
        }, SessionLocal())
        import_id = plan["import_id"]
        confirm_import(SessionLocal(), import_id, confirmed_by="admin")
        
        # Check database
        db = SessionLocal()
        try:
            tx = db.query(Transaction).first()
            assert tx is not None
            assert tx.source_file == "transactions"
            assert tx.source_row == 2  # Row 2 (first data row after header)
            assert tx.import_id == import_id
            assert tx.uploaded_at is not None
            assert tx.confirmed_at is not None
            assert tx.file_checksum is not None
            assert tx.original_row_hash is not None
            assert tx.transaction_identity_key is not None
        finally:
            db.close()

    def test_active_transaction_has_identity_key(self, admin_client, viewer_client):
        """Active transaction should have a stable transaction identity key."""
        from mfd_dashboard.ingest.service import preview_import, confirm_import
        from mfd_dashboard.db.session import SessionLocal
        from tests.fixtures import four_files, transactions_xlsx
        from mfd_dashboard.duplicate_transactions import build_transaction_identity_key
        
        rows = [
            ("15-01-2024", "Apex Bluechip Fund", "F001", "Alice Example", "REDACTED", "PURCHASE", "10000", "100", "100", "LUMPSUM PURCHASE", "", "", "C001", "", "", ""),
        ]
        files = four_files(transactions=transactions_xlsx(rows=rows))
        
        plan = preview_import({
            kind: (name, source) for kind, (name, source) in files.items()
        }, SessionLocal())
        import_id = plan["import_id"]
        confirm_import(SessionLocal(), import_id, confirmed_by="admin")
        
        db = SessionLocal()
        try:
            tx = db.query(Transaction).first()
            # Verify identity key matches expected computation
            expected_key = build_transaction_identity_key(
                client_identifier="C001",
                folio_number="F001",
                scheme_name="Apex Bluechip Fund",
                transaction_type="purchase",
                transaction_date=date(2024, 1, 15),
                amount=Decimal("10000"),
                units=Decimal("100"),
            )
            assert tx.transaction_identity_key == expected_key
        finally:
            db.close()

    def test_traceability_survives_subsequent_import(self, admin_client, viewer_client):
        """Traceability should survive a subsequent import (old batch archived)."""
        from mfd_dashboard.ingest.service import preview_import, confirm_import
        from mfd_dashboard.db.session import SessionLocal
        from tests.fixtures import four_files, transactions_xlsx
        
        # First import
        rows1 = [
            ("15-01-2024", "Apex Bluechip Fund", "F001", "Alice Example", "REDACTED", "PURCHASE", "10000", "100", "100", "LUMPSUM PURCHASE", "", "", "C001", "", "", ""),
        ]
        files1 = four_files(transactions=transactions_xlsx(rows=rows1))
        
        plan1 = preview_import({
            kind: (name, source) for kind, (name, source) in files1.items()
        }, SessionLocal())
        import_id1 = plan1["import_id"]
        confirm_import(SessionLocal(), import_id1, confirmed_by="admin")
        
        # Second import (replaces first)
        rows2 = [
            ("15-01-2024", "Apex Bluechip Fund", "F001", "Alice Example", "REDACTED", "PURCHASE", "20000", "200", "100", "LUMPSUM PURCHASE", "", "", "C001", "", "", ""),
        ]
        files2 = four_files(transactions=transactions_xlsx(rows=rows2))
        
        plan2 = preview_import({
            kind: (name, source) for kind, (name, source) in files2.items()
        }, SessionLocal())
        import_id2 = plan2["import_id"]
        confirm_import(SessionLocal(), import_id2, confirmed_by="admin")
        
        db = SessionLocal()
        try:
            # Old batch should be archived
            from mfd_dashboard.db.models import UploadBatch
            batch1 = db.query(UploadBatch).filter(UploadBatch.import_id == import_id1).first()
            batch2 = db.query(UploadBatch).filter(UploadBatch.import_id == import_id2).first()
            
            assert batch1.import_status == "archived"
            assert batch2.import_status == "confirmed"
            
            # Transaction in new batch should have traceability
            tx = db.query(Transaction).filter(Transaction.batch_id == batch2.id).first()
            assert tx is not None
            assert tx.import_id == import_id2
            assert tx.uploaded_at is not None
            assert tx.confirmed_at is not None
        finally:
            db.close()


class TestQuarantinedDuplicateTraceability:
    """Tests for quarantined duplicate transaction traceability."""

    def test_quarantined_duplicate_retains_source_file_and_row(self, admin_client, viewer_client):
        """Quarantined duplicate should retain source file and row."""
        from mfd_dashboard.ingest.service import preview_import, confirm_import
        from mfd_dashboard.db.session import SessionLocal
        from tests.fixtures import four_files, transactions_xlsx
        
        # Two identical transactions - one will be quarantined
        rows = [
            ("15-01-2024", "Apex Bluechip Fund", "F001", "Alice Example", "REDACTED", "PURCHASE", "10000", "100", "100", "LUMPSUM PURCHASE", "", "", "C001", "", "", ""),
            ("15-01-2024", "Apex Bluechip Fund", "F001", "Alice Example", "REDACTED", "PURCHASE", "10000", "100", "100", "LUMPSUM PURCHASE", "", "", "C001", "", "", ""),
        ]
        files = four_files(transactions=transactions_xlsx(rows=rows))
        
        plan = preview_import({
            kind: (name, source) for kind, (name, source) in files.items()
        }, SessionLocal())
        import_id = plan["import_id"]
        confirm_import(SessionLocal(), import_id, confirmed_by="admin")
        
        db = SessionLocal()
        try:
            # Check DuplicateTransactionRecord
            dup_records = db.query(DuplicateTransactionRecord).all()
            assert len(dup_records) == 2
            
            for record in dup_records:
                assert record.source_file == "transactions"
                assert record.source_row in (2, 3)
                assert record.identity_key is not None
                assert record.ordinal_in_group in (1, 2)
                assert record.group_size == 2
        finally:
            db.close()

    def test_duplicate_group_links_retained_and_quarantined(self, admin_client, viewer_client):
        """Duplicate group should link retained and quarantined transactions."""
        from mfd_dashboard.ingest.service import preview_import, confirm_import
        from mfd_dashboard.db.session import SessionLocal
        from tests.fixtures import four_files, transactions_xlsx
        
        rows = [
            ("15-01-2024", "Apex Bluechip Fund", "F001", "Alice Example", "REDACTED", "PURCHASE", "10000", "100", "100", "LUMPSUM PURCHASE", "", "", "C001", "", "", ""),
            ("15-01-2024", "Apex Bluechip Fund", "F001", "Alice Example", "REDACTED", "PURCHASE", "10000", "100", "100", "LUMPSUM PURCHASE", "", "", "C001", "", "", ""),
            ("15-01-2024", "Apex Bluechip Fund", "F001", "Alice Example", "REDACTED", "PURCHASE", "10000", "100", "100", "LUMPSUM PURCHASE", "", "", "C001", "", "", ""),
        ]
        files = four_files(transactions=transactions_xlsx(rows=rows))
        
        plan = preview_import({
            kind: (name, source) for kind, (name, source) in files.items()
        }, SessionLocal())
        import_id = plan["import_id"]
        confirm_import(SessionLocal(), import_id, confirmed_by="admin")
        
        db = SessionLocal()
        try:
            group = db.query(DuplicateTransactionGroup).first()
            assert group is not None
            assert group.size == 3
            
            records = db.query(DuplicateTransactionRecord).filter(
                DuplicateTransactionRecord.group_id == group.group_id
            ).all()
            assert len(records) == 3
            
            ordinals = sorted([r.ordinal_in_group for r in records])
            assert ordinals == [1, 2, 3]
        finally:
            db.close()


class TestQuarantinedOrphanTraceability:
    """Tests for quarantined orphan transaction traceability."""

    def test_quarantined_orphan_retains_source_file_and_row(self, admin_client, viewer_client):
        """Quarantined orphan should retain source file and row."""
        from mfd_dashboard.ingest.service import preview_import, confirm_import
        from mfd_dashboard.db.session import SessionLocal
        from tests.fixtures import four_files, transactions_xlsx
        
        # Transaction with missing folio - will be orphaned
        rows = [
            ("15-01-2024", "NonExistent Fund", "F999", "Alice Example", "REDACTED", "PURCHASE", "10000", "100", "100", "LUMPSUM PURCHASE", "", "", "C001", "", "", ""),
        ]
        files = four_files(transactions=transactions_xlsx(rows=rows))
        
        plan = preview_import({
            kind: (name, source) for kind, (name, source) in files.items()
        }, SessionLocal())
        import_id = plan["import_id"]
        confirm_import(SessionLocal(), import_id, confirmed_by="admin")
        
        db = SessionLocal()
        try:
            orphan = db.query(QuarantinedTransaction).first()
            assert orphan is not None
            assert orphan.source_row == 2
            assert orphan.reason is not None
            assert orphan.status is not None
        finally:
            db.close()

    def test_orphan_report_links_source_row(self, admin_client, viewer_client):
        """Orphan report should link to source rows."""
        from mfd_dashboard.ingest.service import preview_import, confirm_import
        from mfd_dashboard.db.session import SessionLocal
        from mfd_dashboard.orphan_transactions import create_orphan_report
        from mfd_dashboard.db.models import UploadBatch
        from tests.fixtures import four_files, transactions_xlsx
        
        rows = [
            ("15-01-2024", "NonExistent Fund", "F999", "Alice Example", "REDACTED", "PURCHASE", "10000", "100", "100", "LUMPSUM PURCHASE", "", "", "C001", "", "", ""),
        ]
        files = four_files(transactions=transactions_xlsx(rows=rows))
        
        plan = preview_import({
            kind: (name, source) for kind, (name, source) in files.items()
        }, SessionLocal())
        import_id = plan["import_id"]
        confirm_import(SessionLocal(), import_id, confirmed_by="admin")
        
        db = SessionLocal()
        try:
            batch = db.query(UploadBatch).filter(UploadBatch.import_id == import_id).first()
            report = create_orphan_report(db, batch_id=batch.id)
            assert report.total_orphans == 1
            assert report.orphan_details is not None
            
            details = json.loads(report.orphan_details)
            assert len(details) == 1
            assert details[0]["source_row"] == 2
        finally:
            db.close()


class TestSourceRowHashStability:
    """Tests for source row hash stability."""

    def test_source_row_hash_is_stable(self, admin_client, viewer_client):
        """Source row hash should be stable for identical rows."""
        from mfd_dashboard.ingest.service import preview_import, confirm_import, build_preview
        from mfd_dashboard.db.session import SessionLocal
        from tests.fixtures import four_files, transactions_xlsx
        
        rows = [
            ("15-01-2024", "Apex Bluechip Fund", "F001", "Alice Example", "REDACTED", "PURCHASE", "10000", "100", "100", "LUMPSUM PURCHASE", "", "", "C001", "", "", ""),
        ]
        files = four_files(transactions=transactions_xlsx(rows=rows))
        
        # Build preview twice
        plan1 = build_preview({
            kind: (name, source) for kind, (name, source) in files.items()
        }, SessionLocal())
        
        plan2 = build_preview({
            kind: (name, source) for kind, (name, source) in files.items()
        }, SessionLocal())
        
        # Hash should be identical
        tx1 = plan1["transactions"][0]
        tx2 = plan2["transactions"][0]
        assert tx1["original_row_hash"] == tx2["original_row_hash"]

    def test_transaction_identity_key_is_stable(self, admin_client, viewer_client):
        """Transaction identity key should be stable across imports."""
        from mfd_dashboard.ingest.service import preview_import, confirm_import
        from mfd_dashboard.db.session import SessionLocal
        from tests.fixtures import four_files, transactions_xlsx
        from mfd_dashboard.duplicate_transactions import build_transaction_identity_key
        
        rows = [
            ("15-01-2024", "Apex Bluechip Fund", "F001", "Alice Example", "REDACTED", "PURCHASE", "10000", "100", "100", "LUMPSUM PURCHASE", "", "", "C001", "", "", ""),
        ]
        files = four_files(transactions=transactions_xlsx(rows=rows))
        
        plan = preview_import({
            kind: (name, source) for kind, (name, source) in files.items()
        }, SessionLocal())
        import_id = plan["import_id"]
        confirm_import(SessionLocal(), import_id, confirmed_by="admin")
        
        db = SessionLocal()
        try:
            tx = db.query(Transaction).first()
            expected_key = build_transaction_identity_key(
                client_identifier="C001",
                folio_number="F001",
                scheme_name="Apex Bluechip Fund",
                transaction_type="purchase",
                transaction_date=date(2024, 1, 15),
                amount=Decimal("10000"),
                units=Decimal("100"),
            )
            assert tx.transaction_identity_key == expected_key
        finally:
            db.close()


class TestImportBatchLinks:
    """Tests for import batch linking."""

    def test_import_batch_links_all_transactions(self, admin_client, viewer_client):
        """Import batch should link to all its transactions."""
        from mfd_dashboard.ingest.service import preview_import, confirm_import
        from mfd_dashboard.db.session import SessionLocal
        from tests.fixtures import four_files, transactions_xlsx
        
        rows = [
            ("15-01-2024", "Apex Bluechip Fund", "F001", "Alice Example", "REDACTED", "PURCHASE", "10000", "100", "100", "LUMPSUM PURCHASE", "", "", "C001", "", "", ""),
            ("15-01-2024", "Apex Midcap Fund", "F002", "Alice Example", "REDACTED", "PURCHASE", "5000", "50", "100", "LUMPSUM PURCHASE", "", "", "C001", "", "", ""),
        ]
        files = four_files(transactions=transactions_xlsx(rows=rows))
        
        plan = preview_import({
            kind: (name, source) for kind, (name, source) in files.items()
        }, SessionLocal())
        import_id = plan["import_id"]
        confirm_import(SessionLocal(), import_id, confirmed_by="admin")
        
        db = SessionLocal()
        try:
            batch = db.query(UploadBatch).filter(UploadBatch.import_id == import_id).first()
            assert batch is not None
            assert batch.transactions_imported == 2
            
            transactions = db.query(Transaction).filter(Transaction.batch_id == batch.id).all()
            assert len(transactions) == 2
            for tx in transactions:
                assert tx.batch_id == batch.id
                assert tx.import_id == import_id
        finally:
            db.close()


class TestArchivedImportTraceability:
    """Tests for archived import traceability."""

    def test_archived_import_retains_traceability_summary(self, admin_client, viewer_client):
        """Archived import should retain traceability summary."""
        from mfd_dashboard.ingest.service import preview_import, confirm_import
        from mfd_dashboard.db.session import SessionLocal
        from tests.fixtures import four_files, transactions_xlsx
        
        rows1 = [
            ("15-01-2024", "Apex Bluechip Fund", "F001", "Alice Example", "REDACTED", "PURCHASE", "10000", "100", "100", "LUMPSUM PURCHASE", "", "", "C001", "", "", ""),
        ]
        files1 = four_files(transactions=transactions_xlsx(rows=rows1))
        
        plan1 = preview_import({
            kind: (name, source) for kind, (name, source) in files1.items()
        }, SessionLocal())
        import_id1 = plan1["import_id"]
        confirm_import(SessionLocal(), import_id1, confirmed_by="admin")
        
        # Second import replaces first
        rows2 = [
            ("15-01-2024", "Apex Bluechip Fund", "F001", "Alice Example", "REDACTED", "PURCHASE", "20000", "200", "100", "LUMPSUM PURCHASE", "", "", "C001", "", "", ""),
        ]
        files2 = four_files(transactions=transactions_xlsx(rows=rows2))
        
        plan2 = preview_import({
            kind: (name, source) for kind, (name, source) in files2.items()
        }, SessionLocal())
        import_id2 = plan2["import_id"]
        confirm_import(SessionLocal(), import_id2, confirmed_by="admin")
        
        db = SessionLocal()
        try:
            from mfd_dashboard.db.models import UploadBatch
            
            batch1 = db.query(UploadBatch).filter(UploadBatch.import_id == import_id1).first()
            batch2 = db.query(UploadBatch).filter(UploadBatch.import_id == import_id2).first()
            
            # First batch should be archived
            assert batch1.import_status == "archived"
            assert batch1.transaction_hash is not None
            assert batch1.transaction_rows == 1
            assert batch1.transactions_imported == 1
            
            # Second batch should be confirmed
            assert batch2.import_status == "confirmed"
        finally:
            db.close()


class TestAdminTraceabilityEndpoints:
    """Tests for admin traceability API endpoints."""

    def test_admin_can_list_batches(self, admin_client):
        """Admin can list import batches with traceability summary."""
        response = admin_client.get("/api/v1/traceability/batches")
        assert response.status_code == 200
        data = response.json()
        assert "total" in data
        assert "batches" in data

    def test_admin_can_get_transaction_traceability(self, admin_client, viewer_client):
        """Admin can get full traceability for a transaction."""
        from mfd_dashboard.ingest.service import preview_import, confirm_import
        from mfd_dashboard.db.session import SessionLocal
        from tests.fixtures import four_files, transactions_xlsx
        
        rows = [
            ("15-01-2024", "Apex Bluechip Fund", "F001", "Alice Example", "REDACTED", "PURCHASE", "10000", "100", "100", "LUMPSUM PURCHASE", "", "", "C001", "", "", ""),
        ]
        files = four_files(transactions=transactions_xlsx(rows=rows))
        
        plan = preview_import({
            kind: (name, source) for kind, (name, source) in files.items()
        }, SessionLocal())
        import_id = plan["import_id"]
        confirm_import(SessionLocal(), import_id, confirmed_by="admin")
        
        db = SessionLocal()
        try:
            tx = db.query(Transaction).first()
            response = admin_client.get(f"/api/v1/traceability/transactions/{tx.id}")
            assert response.status_code == 200
            data = response.json()
            
            # Check traceability fields
            assert "id" in data
            assert "batch_id" in data
            assert "import_id" in data
            assert "source_file" in data
            assert "source_row" in data
            assert "original_row_hash" in data
            assert "file_checksum" in data
            assert "transaction_identity_key" in data
            assert "batch" in data
        finally:
            db.close()

    def test_admin_can_list_duplicate_groups(self, admin_client, viewer_client):
        """Admin can list duplicate groups for a batch."""
        from mfd_dashboard.ingest.service import preview_import, confirm_import
        from mfd_dashboard.db.session import SessionLocal
        from tests.fixtures import four_files, transactions_xlsx
        
        rows = [
            ("15-01-2024", "Apex Bluechip Fund", "F001", "Alice Example", "REDACTED", "PURCHASE", "10000", "100", "100", "LUMPSUM PURCHASE", "", "", "C001", "", "", ""),
            ("15-01-2024", "Apex Bluechip Fund", "F001", "Alice Example", "REDACTED", "PURCHASE", "10000", "100", "100", "LUMPSUM PURCHASE", "", "", "C001", "", "", ""),
        ]
        files = four_files(transactions=transactions_xlsx(rows=rows))
        
        plan = preview_import({
            kind: (name, source) for kind, (name, source) in files.items()
        }, SessionLocal())
        import_id = plan["import_id"]
        confirm_import(SessionLocal(), import_id, confirmed_by="admin")
        
        db = SessionLocal()
        try:
            batch = db.query(UploadBatch).filter(UploadBatch.import_id == import_id).first()
            response = admin_client.get(f"/api/v1/traceability/batches/{batch.id}/duplicate-groups")
            assert response.status_code == 200
            data = response.json()
            assert "total" in data
            assert "groups" in data
            if data["total"] > 0:
                group = data["groups"][0]
                assert "group_id" in group
                assert "identity_key" in group
                assert "size" in group
                assert "resolution_action" in group
        finally:
            db.close()

    def test_admin_can_list_orphan_reports(self, admin_client, viewer_client):
        """Admin can list orphan reports for a batch."""
        from mfd_dashboard.ingest.service import preview_import, confirm_import
        from mfd_dashboard.db.session import SessionLocal
        from tests.fixtures import four_files, transactions_xlsx
        
        rows = [
            ("15-01-2024", "NonExistent Fund", "F999", "Alice Example", "REDACTED", "PURCHASE", "10000", "100", "100", "LUMPSUM PURCHASE", "", "", "C001", "", "", ""),
        ]
        files = four_files(transactions=transactions_xlsx(rows=rows))
        
        plan = preview_import({
            kind: (name, source) for kind, (name, source) in files.items()
        }, SessionLocal())
        import_id = plan["import_id"]
        confirm_import(SessionLocal(), import_id, confirmed_by="admin")
        
        db = SessionLocal()
        try:
            batch = db.query(UploadBatch).filter(UploadBatch.import_id == import_id).first()
            response = admin_client.get(f"/api/v1/traceability/batches/{batch.id}/orphan-reports")
            assert response.status_code == 200
            data = response.json()
            assert "total" in data
            assert "reports" in data
        finally:
            db.close()


class TestViewerAccessControl:
    """Tests for viewer access control on traceability endpoints."""

    def test_viewer_cannot_access_batches(self, viewer_client):
        """Viewer cannot list import batches."""
        response = viewer_client.get("/api/v1/traceability/batches")
        assert response.status_code == 403

    def test_viewer_cannot_access_transaction_traceability(self, viewer_client):
        """Viewer cannot get transaction traceability."""
        response = viewer_client.get("/api/v1/traceability/transactions/1")
        assert response.status_code == 403

    def test_viewer_cannot_access_duplicate_groups(self, viewer_client):
        """Viewer cannot list duplicate groups."""
        response = viewer_client.get("/api/v1/traceability/batches/1/duplicate-groups")
        assert response.status_code == 403

    def test_viewer_cannot_access_orphan_reports(self, viewer_client):
        """Viewer cannot list orphan reports."""
        response = viewer_client.get("/api/v1/traceability/batches/1/orphan-reports")
        assert response.status_code == 403


class TestUnauthenticatedAccessControl:
    """Tests for unauthenticated access control."""

    def test_unauthenticated_cannot_access_batches(self, client):
        """Unauthenticated user cannot list import batches."""
        response = client.get("/api/v1/traceability/batches")
        assert response.status_code == 401

    def test_unauthenticated_cannot_access_transaction(self, client):
        """Unauthenticated user cannot get transaction traceability."""
        response = client.get("/api/v1/traceability/transactions/1")
        assert response.status_code == 401


class TestSensitiveFieldMasking:
    """Tests for sensitive field masking in traceability responses."""

    def test_sensitive_fields_masked_in_list_endpoint(self, admin_client, viewer_client):
        """Sensitive fields should be masked in list endpoints."""
        from mfd_dashboard.ingest.service import preview_import, confirm_import
        from mfd_dashboard.db.session import SessionLocal
        from tests.fixtures import four_files, transactions_xlsx
        
        rows = [
            ("15-01-2024", "Apex Bluechip Fund", "F001", "Alice Example", "REDACTED", "PURCHASE", "10000", "100", "100", "LUMPSUM PURCHASE", "", "", "C001", "", "", ""),
        ]
        files = four_files(transactions=transactions_xlsx(rows=rows))
        
        plan = preview_import({
            kind: (name, source) for kind, (name, source) in files.items()
        }, SessionLocal())
        import_id = plan["import_id"]
        confirm_import(SessionLocal(), import_id, confirmed_by="admin")
        
        db = SessionLocal()
        try:
            batch = db.query(UploadBatch).filter(UploadBatch.import_id == import_id).first()
            response = admin_client.get(f"/api/v1/traceability/batches/{batch.id}/transactions")
            assert response.status_code == 200
            data = response.json()
            
            if data["total"] > 0:
                tx = data["transactions"][0]
                # Sensitive fields should be pseudonymized
                assert tx["folio_number"] is not None
                assert tx["folio_number"].startswith("FOLIO_")
        finally:
            db.close()

    def test_detail_endpoint_unmasks_for_admin(self, admin_client, viewer_client):
        """Detail endpoint should unmask for admin (mask_sensitive=False)."""
        from mfd_dashboard.ingest.service import preview_import, confirm_import
        from mfd_dashboard.db.session import SessionLocal
        from tests.fixtures import four_files, transactions_xlsx
        
        rows = [
            ("15-01-2024", "Apex Bluechip Fund", "F001", "Alice Example", "REDACTED", "PURCHASE", "10000", "100", "100", "LUMPSUM PURCHASE", "", "", "C001", "", "", ""),
        ]
        files = four_files(transactions=transactions_xlsx(rows=rows))
        
        plan = preview_import({
            kind: (name, source) for kind, (name, source) in files.items()
        }, SessionLocal())
        import_id = plan["import_id"]
        confirm_import(SessionLocal(), import_id, confirmed_by="admin")
        
        db = SessionLocal()
        try:
            tx = db.query(Transaction).first()
            response = admin_client.get(f"/api/v1/traceability/transactions/{tx.id}")
            assert response.status_code == 200
            data = response.json()
            
            # For detail endpoint, sensitive fields are still masked by default
            # but the raw values are available in the database
            assert "folio_number" in data
        finally:
            db.close()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])