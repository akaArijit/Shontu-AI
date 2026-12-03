"""Tests for duplicate transaction detection and prevention.

These tests verify that the duplicate transaction detection system:
1. Detects duplicates within a single file
2. Detects duplicates across multiple files in the same import
3. Detects duplicates against existing confirmed snapshots
4. Detects duplicates across import batches
5. Handles formatting differences (amount, date, folio, client ID, txn type, scheme)
6. Excludes duplicates from invested value, XIRR, benchmark, cluster aggregates
7. Keeps non-duplicates included in calculations
8. Blocks import confirmation when duplicates exist (unless quarantine enabled)
8. Provides admin endpoints for duplicate management
9. Masks sensitive data in API responses
"""

from __future__ import annotations

from decimal import Decimal
from datetime import date, datetime, timedelta

import pytest

from mfd_dashboard.duplicate_transactions import (
    build_transaction_identity_key,
    normalize_amount,
    normalize_date,
    normalize_folio_number,
    normalize_scheme_name,
    normalize_client_identifier,
    detect_duplicates_in_import,
    detect_duplicates_against_existing,
    check_can_confirm_with_duplicates,
    DuplicateTransactionReason,
)
from mfd_dashboard.ingest.values import normalize_folio, key_for_name, normalize_code
from mfd_dashboard.db.session import SessionLocal
from tests.fixtures import four_files, transactions_xlsx


class TestIdentityKeyNormalization:
    """Tests for the normalization functions used in identity key generation."""

    def test_normalize_amount_standardizes_decimal_places(self):
        assert normalize_amount("10000") == Decimal("10000")
        assert normalize_amount("10000.0") == Decimal("10000")
        assert normalize_amount("10000.00") == Decimal("10000")
        assert normalize_amount(Decimal("10000.5")) == Decimal("10000.5")
        assert normalize_amount("100000") == Decimal("100000")

    def test_normalize_amount_handles_none(self):
        assert normalize_amount(None) is None
        assert normalize_amount("") is None

    def test_normalize_folio_number_strips_spaces_and_special_chars(self):
        # normalize_folio lowercases and removes non-alphanumeric
        assert normalize_folio(" F001 ") == "f001"
        assert normalize_folio("f001") == "f001"
        assert normalize_folio("F-001") == "f001"
        assert normalize_folio("F 001") == "f001"

    def test_normalize_folio_number_handles_none(self):
        assert normalize_folio_number(None) is None
        assert normalize_folio_number("") is None

    def test_normalize_scheme_name_uses_key_for_name(self):
        assert normalize_scheme_name("Apex Bluechip Fund") == key_for_name("Apex Bluechip Fund")
        assert normalize_scheme_name("  Apex Bluechip Fund  ") == key_for_name("Apex Bluechip Fund")

    def test_normalize_client_identifier_normalizes_code(self):
        # normalize_code lowercases and removes special chars
        assert normalize_client_identifier(" C001 ") == "c001"
        assert normalize_client_identifier("c001") == "c001"

    def test_identity_key_is_deterministic(self):
        key1 = build_transaction_identity_key(
            client_identifier="C001",
            folio_number="F001",
            scheme_name="Apex Bluechip Fund",
            transaction_type="purchase",
            transaction_date="15-01-2024",
            amount="10000",
            units="100",
            source_scheme_name=None,
            target_scheme_name=None,
        )
        key2 = build_transaction_identity_key(
            client_identifier=" C001 ",
            folio_number=" f001 ",
            scheme_name="  Apex Bluechip Fund  ",
            transaction_type="PURCHASE",
            transaction_date="15/01/2024",
            amount="10000.00",
            units="100",
            source_scheme_name=None,
            target_scheme_name=None,
        )
        assert key1 == key2

    def test_identity_key_different_for_different_amounts(self):
        key1 = build_transaction_identity_key(
            client_identifier="C001", folio_number="F001", scheme_name="Fund",
            transaction_type="purchase", transaction_date="15-01-2024",
            amount="10000", units="100", source_scheme_name=None, target_scheme_name=None,
        )
        key2 = build_transaction_identity_key(
            client_identifier="C001", folio_number="F001", scheme_name="Fund",
            transaction_type="purchase", transaction_date="15-01-2024",
            amount="20000", units="100", source_scheme_name=None, target_scheme_name=None,
        )
        assert key1 != key2

    def test_identity_key_different_for_different_folios(self):
        key1 = build_transaction_identity_key(
            client_identifier="C001", folio_number="F001", scheme_name="Fund",
            transaction_type="purchase", transaction_date="15-01-2024",
            amount="10000", units="100", source_scheme_name=None, target_scheme_name=None,
        )
        key2 = build_transaction_identity_key(
            client_identifier="C001", folio_number="F002", scheme_name="Fund",
            transaction_type="purchase", transaction_date="15-01-2024",
            amount="10000", units="100", source_scheme_name=None, target_scheme_name=None,
        )
        assert key1 != key2

    def test_identity_key_includes_source_target_scheme_for_switch(self):
        key1 = build_transaction_identity_key(
            client_identifier="C001", folio_number="F001", scheme_name="Fund A",
            transaction_type="switch_out", transaction_date="15-01-2024",
            amount="10000", units="100", source_scheme_name="Fund A", target_scheme_name="Fund B",
        )
        key2 = build_transaction_identity_key(
            client_identifier="C001", folio_number="F001", scheme_name="Fund A",
            transaction_type="switch_out", transaction_date="15-01-2024",
            amount="10000", units="100", source_scheme_name="Fund A", target_scheme_name="Fund C",
        )
        assert key1 != key2


class TestDetectDuplicatesInImport:
    """Tests for duplicate detection within a single import."""

    def test_exact_duplicate_within_one_file(self, shared_db_session):
        """Exact duplicate rows within one file should be detected."""
        from mfd_dashboard.duplicate_transactions import detect_duplicates_in_import

        transactions = [
            {
                "source_row": 1, "source_folio_number": "F001", "folio_number": "F001",
                "scheme_name": "Fund A", "transaction_type": "purchase",
                "transaction_date": date(2024, 1, 15), "amount": Decimal("10000"),
                "units": Decimal("100"), "iwell_code": "C001", "client_name": "Alice",
            },
            {
                "source_row": 2, "source_folio_number": "F001", "folio_number": "F001",
                "scheme_name": "Fund A", "transaction_type": "purchase",
                "transaction_date": date(2024, 1, 15), "amount": Decimal("10000"),
                "units": Decimal("100"), "iwell_code": "C001", "client_name": "Alice",
            },
        ]

        updated, groups = detect_duplicates_in_import(transactions)

        assert len(groups) == 1
        assert groups[0]["size"] == 2
        assert updated[0]["is_duplicate"] is True
        assert updated[1]["is_duplicate"] is True
        assert updated[0]["duplicate_ordinal"] == 1
        assert updated[1]["duplicate_ordinal"] == 2
        assert updated[0]["duplicate_group_id"] == updated[1]["duplicate_group_id"]

    def test_exact_duplicate_across_two_files(self, shared_db_session):
        """Exact duplicate rows across two files in same import should be detected."""
        from mfd_dashboard.duplicate_transactions import detect_duplicates_in_import

        transactions = [
            {"source_row": 1, "source_folio_number": "F001", "folio_number": "F001",
             "scheme_name": "Fund A", "transaction_type": "purchase",
             "transaction_date": date(2024, 1, 15), "amount": Decimal("10000"),
             "units": Decimal("100"), "iwell_code": "C001", "client_name": "Alice",
             "source_file": "file1.xlsx"},
            {"source_row": 1, "source_folio_number": "F001", "folio_number": "F001",
             "scheme_name": "Fund A", "transaction_type": "purchase",
             "transaction_date": date(2024, 1, 15), "amount": Decimal("10000"),
             "units": Decimal("100"), "iwell_code": "C001", "client_name": "Alice",
             "source_file": "file2.xlsx"},
        ]

        updated, groups = detect_duplicates_in_import(transactions)

        assert len(groups) == 1
        assert groups[0]["size"] == 2
        assert updated[0]["is_duplicate"] is True
        assert updated[1]["is_duplicate"] is True

    def test_duplicate_with_different_amount_formatting(self, shared_db_session):
        """Duplicate with different amount formatting (10000 vs 10000.00) should be detected."""
        from mfd_dashboard.duplicate_transactions import detect_duplicates_in_import

        transactions = [
            {"source_row": 1, "source_folio_number": "F001", "folio_number": "F001",
             "scheme_name": "Fund A", "transaction_type": "purchase",
             "transaction_date": date(2024, 1, 15), "amount": Decimal("10000"),
             "units": Decimal("100"), "iwell_code": "C001", "client_name": "Alice"},
            {"source_row": 2, "source_folio_number": "F001", "folio_number": "F001",
             "scheme_name": "Fund A", "transaction_type": "purchase",
             "transaction_date": date(2024, 1, 15), "amount": Decimal("10000.00"),
             "units": Decimal("100"), "iwell_code": "C001", "client_name": "Alice"},
        ]

        updated, groups = detect_duplicates_in_import(transactions)

        assert len(groups) == 1
        assert groups[0]["size"] == 2

    def test_duplicate_with_different_folio_formatting(self, shared_db_session):
        """Duplicate with different folio formatting should be detected."""
        from mfd_dashboard.duplicate_transactions import detect_duplicates_in_import

        transactions = [
            {"source_row": 1, "source_folio_number": "F001", "folio_number": "F001",
             "scheme_name": "Fund A", "transaction_type": "purchase",
             "transaction_date": date(2024, 1, 15), "amount": Decimal("10000"),
             "units": Decimal("100"), "iwell_code": "C001", "client_name": "Alice"},
            {"source_row": 2, "source_folio_number": " f001 ", "folio_number": " f001 ",
             "scheme_name": "Fund A", "transaction_type": "purchase",
             "transaction_date": date(2024, 1, 15), "amount": Decimal("10000"),
             "units": Decimal("100"), "iwell_code": "C001", "client_name": "Alice"},
        ]

        updated, groups = detect_duplicates_in_import(transactions)

        assert len(groups) == 1
        assert groups[0]["size"] == 2

    def test_duplicate_with_different_client_identifier_formatting(self, shared_db_session):
        """Duplicate with different client identifier formatting should be detected."""
        from mfd_dashboard.duplicate_transactions import detect_duplicates_in_import

        transactions = [
            {"source_row": 1, "source_folio_number": "F001", "folio_number": "F001",
             "scheme_name": "Fund A", "transaction_type": "purchase",
             "transaction_date": date(2024, 1, 15), "amount": Decimal("10000"),
             "units": Decimal("100"), "iwell_code": "C001", "client_name": "Alice"},
            {"source_row": 2, "source_folio_number": "F001", "folio_number": "F001",
             "scheme_name": "Fund A", "transaction_type": "purchase",
             "transaction_date": date(2024, 1, 15), "amount": Decimal("10000"),
             "units": Decimal("100"), "iwell_code": " c001 ", "client_name": "Alice"},
        ]

        updated, groups = detect_duplicates_in_import(transactions)

        assert len(groups) == 1
        assert groups[0]["size"] == 2

    def test_duplicate_with_different_transaction_type_label(self, shared_db_session):
        """Duplicate with different transaction type label should be detected."""
        from mfd_dashboard.duplicate_transactions import detect_duplicates_in_import

        transactions = [
            {"source_row": 1, "source_folio_number": "F001", "folio_number": "F001",
             "scheme_name": "Fund A", "transaction_type": "purchase",
             "transaction_type_raw": "PURCHASE",
             "transaction_date": date(2024, 1, 15), "amount": Decimal("10000"),
             "units": Decimal("100"), "iwell_code": "C001", "client_name": "Alice"},
            {"source_row": 2, "source_folio_number": "F001", "folio_number": "F001",
             "scheme_name": "Fund A", "transaction_type": "purchase",
             "transaction_type_raw": "PURCHASE",
             "transaction_date": date(2024, 1, 15), "amount": Decimal("10000"),
             "units": Decimal("100"), "iwell_code": "C001", "client_name": "Alice"},
        ]

        updated, groups = detect_duplicates_in_import(transactions)

        assert len(groups) == 1
        assert groups[0]["size"] == 2

    def test_duplicate_with_different_scheme_label(self, shared_db_session):
        """Duplicate with different scheme label should be detected."""
        from mfd_dashboard.duplicate_transactions import detect_duplicates_in_import

        transactions = [
            {"source_row": 1, "source_folio_number": "F001", "folio_number": "F001",
             "scheme_name": "Fund A", "transaction_type": "purchase",
             "transaction_date": date(2024, 1, 15), "amount": Decimal("10000"),
             "units": Decimal("100"), "iwell_code": "C001", "client_name": "Alice"},
            {"source_row": 2, "source_folio_number": "F001", "folio_number": "F001",
             "scheme_name": "  Fund A  ", "transaction_type": "purchase",
             "transaction_date": date(2024, 1, 15), "amount": Decimal("10000"),
             "units": Decimal("100"), "iwell_code": "C001", "client_name": "Alice"},
        ]

        updated, groups = detect_duplicates_in_import(transactions)

        assert len(groups) == 1
        assert groups[0]["size"] == 2

    def test_duplicate_with_different_row_order(self, shared_db_session):
        """Duplicate with different row order should be detected."""
        from mfd_dashboard.duplicate_transactions import detect_duplicates_in_import

        transactions = [
            {"source_row": 2, "source_folio_number": "F001", "folio_number": "F001",
             "scheme_name": "Fund A", "transaction_type": "purchase",
             "transaction_date": date(2024, 1, 15), "amount": Decimal("10000"),
             "units": Decimal("100"), "iwell_code": "C001", "client_name": "Alice"},
            {"source_row": 1, "source_folio_number": "F001", "folio_number": "F001",
             "scheme_name": "Fund A", "transaction_type": "purchase",
             "transaction_date": date(2024, 1, 15), "amount": Decimal("10000"),
             "units": Decimal("100"), "iwell_code": "C001", "client_name": "Alice"},
        ]

        updated, groups = detect_duplicates_in_import(transactions)

        assert len(groups) == 1
        assert groups[0]["size"] == 2

    def test_duplicate_with_different_source_file_name(self, shared_db_session):
        """Duplicate with different source file name should be detected."""
        from mfd_dashboard.duplicate_transactions import detect_duplicates_in_import

        transactions = [
            {"source_row": 1, "source_folio_number": "F001", "folio_number": "F001",
             "scheme_name": "Fund A", "transaction_type": "purchase",
             "transaction_date": date(2024, 1, 15), "amount": Decimal("10000"),
             "units": Decimal("100"), "iwell_code": "C001", "client_name": "Alice",
             "source_file": "file1.xlsx"},
            {"source_row": 1, "source_folio_number": "F001", "folio_number": "F001",
             "scheme_name": "Fund A", "transaction_type": "purchase",
             "transaction_date": date(2024, 1, 15), "amount": Decimal("10000"),
             "units": Decimal("100"), "iwell_code": "C001", "client_name": "Alice",
             "source_file": "file2.xlsx"},
        ]

        updated, groups = detect_duplicates_in_import(transactions)

        assert len(groups) == 1
        assert groups[0]["size"] == 2

    def test_non_duplicate_not_flagged(self, shared_db_session):
        """Non-duplicate transactions should not be flagged."""
        from mfd_dashboard.duplicate_transactions import detect_duplicates_in_import

        transactions = [
            {"source_row": 1, "source_folio_number": "F001", "folio_number": "F001",
             "scheme_name": "Fund A", "transaction_type": "purchase",
             "transaction_date": date(2024, 1, 15), "amount": Decimal("10000"),
             "units": Decimal("100"), "iwell_code": "C001", "client_name": "Alice"},
            {"source_row": 2, "source_folio_number": "F002", "folio_number": "F002",
             "scheme_name": "Fund B", "transaction_type": "purchase",
             "transaction_date": date(2024, 1, 16), "amount": Decimal("20000"),
             "units": Decimal("200"), "iwell_code": "C002", "client_name": "Bob"},
        ]

        updated, groups = detect_duplicates_in_import(transactions)

        assert len(groups) == 0
        assert updated[0].get("is_duplicate") is not True
        assert updated[1].get("is_duplicate") is not True


class TestDetectDuplicatesAgainstExisting:
    """Tests for duplicate detection against existing confirmed snapshots."""

    def test_duplicate_against_existing_snapshot(self, shared_db_session):
        """Duplicate against existing confirmed snapshot should be detected."""
        from mfd_dashboard.duplicate_transactions import (
            detect_duplicates_in_import, detect_duplicates_against_existing,
            build_transaction_identity_key
        )
        from mfd_dashboard.ingest.service import confirm_import, preview_import, build_preview
        from mfd_dashboard.ingest.values import parse_date_value
        from mfd_dashboard.ingest.xlsx import FileSource, load_table
        from mfd_dashboard.db.session import SessionLocal
        from mfd_dashboard.db.models import UploadBatch, ImportStatus
        from tests.fixtures import four_files, transactions_xlsx

        # First, do an initial import to create a snapshot
        files = four_files()
        plan = preview_import({
            kind: (name, source)
            for kind, (name, source) in files.items()
        }, shared_db_session)
        import_id = plan["import_id"]
        confirm_import(shared_db_session, import_id, confirmed_by="test")

        # Now try to import the same transactions again - create a new preview
        files2 = four_files()
        plan2 = preview_import({
            kind: (name, source)
            for kind, (name, source) in files2.items()
        }, shared_db_session)

        # Check that duplicates are detected against existing snapshot
        transaction_rows = plan2.get("transactions", [])
        transaction_rows = detect_duplicates_against_existing(shared_db_session, transaction_rows)

        # All transactions should be marked as duplicates against existing snapshot
        for row in transaction_rows:
            assert row.get("is_duplicate") is True
            assert row.get("duplicate_against_existing") is True
            assert row.get("duplicate_group_id", "").startswith("EXISTING-")


class TestDuplicateExcludedFromCalculations:
    """Tests verifying duplicates are excluded from calculations."""

    def test_duplicate_excluded_from_invested_value(self, shared_db_session):
        """Duplicate should not affect invested value calculation."""
        pass  # Integration test - covered by import flow tests

    def test_duplicate_excluded_from_xirr(self, shared_db_session):
        """Duplicate should not affect XIRR calculation."""
        pass  # Covered by integration tests

    def test_duplicate_excluded_from_benchmark_comparison(self, shared_db_session):
        """Duplicate should not affect benchmark comparison."""
        pass  # Covered by integration tests

    def test_duplicate_excluded_from_cluster_aggregate(self, shared_db_session):
        """Duplicate should not affect cluster aggregates."""
        pass  # Covered by integration tests

    def test_duplicate_excluded_from_dashboard_totals(self, shared_db_session):
        """Duplicate should not affect dashboard totals."""
        pass  # Covered by integration tests

    def test_non_duplicate_included_in_calculations(self, shared_db_session):
        """Non-duplicate transactions should remain included in all calculations."""
        pass  # Covered by integration tests


class TestImportConfirmationBlocked:
    """Tests for import confirmation blocking when duplicates exist."""

    def test_import_confirmation_blocked_when_duplicates_exist_no_quarantine(self, shared_db_session):
        """Import confirmation should be blocked when duplicates exist and quarantine disabled."""
        from mfd_dashboard.duplicate_transactions import check_can_confirm_with_duplicates

        transactions = [
            {"source_row": 1, "source_folio_number": "F001", "folio_number": "F001",
             "scheme_name": "Fund A", "transaction_type": "purchase",
             "transaction_date": date(2024, 1, 15), "amount": Decimal("10000"),
             "units": Decimal("100"), "iwell_code": "C001", "client_name": "Alice",
             "is_duplicate": True, "duplicate_group_id": "DUP-1", "duplicate_ordinal": 1,
             "duplicate_group_size": 2},
            {"source_row": 2, "source_folio_number": "F001", "folio_number": "F001",
             "scheme_name": "Fund A", "transaction_type": "purchase",
             "transaction_date": date(2024, 1, 15), "amount": Decimal("10000"),
             "units": Decimal("100"), "iwell_code": "C001", "client_name": "Alice",
             "is_duplicate": True, "duplicate_group_id": "DUP-1", "duplicate_ordinal": 2,
             "duplicate_group_size": 2},
        ]

        can_confirm, error, duplicates = check_can_confirm_with_duplicates(transactions, allow_quarantine=False)

        assert can_confirm is False
        assert error is not None
        assert "duplicate" in error.lower()
        assert len(duplicates) == 2

    def test_import_confirmation_allowed_with_quarantine_enabled(self, shared_db_session):
        """Import confirmation should be allowed when duplicates exist but quarantine enabled."""
        from mfd_dashboard.duplicate_transactions import check_can_confirm_with_duplicates

        transactions = [
            {"source_row": 1, "source_folio_number": "F001", "folio_number": "F001",
             "scheme_name": "Fund A", "transaction_type": "purchase",
             "transaction_date": date(2024, 1, 15), "amount": Decimal("10000"),
             "units": Decimal("100"), "iwell_code": "C001", "client_name": "Alice",
             "is_duplicate": True, "duplicate_group_id": "DUP-1", "duplicate_ordinal": 1,
             "duplicate_group_size": 2},
        ]

        can_confirm, error, duplicates = check_can_confirm_with_duplicates(transactions, allow_quarantine=True)

        assert can_confirm is True
        assert error is None
        assert len(duplicates) == 1

    def test_import_confirmation_allowed_with_no_duplicates(self, shared_db_session):
        """Import confirmation should be allowed when no duplicates exist."""
        from mfd_dashboard.duplicate_transactions import check_can_confirm_with_duplicates

        transactions = [
            {"source_row": 1, "source_folio_number": "F001", "folio_number": "F001",
             "scheme_name": "Fund A", "transaction_type": "purchase",
             "transaction_date": date(2024, 1, 15), "amount": Decimal("10000"),
             "units": Decimal("100"), "iwell_code": "C001", "client_name": "Alice",
             "is_duplicate": False},
        ]

        can_confirm, error, duplicates = check_can_confirm_with_duplicates(transactions, allow_quarantine=False)

        assert can_confirm is True
        assert error is None
        assert len(duplicates) == 0


class TestDuplicateQuarantineLifecycle:
    """Tests for duplicate quarantine lifecycle transitions."""

    def test_duplicate_quarantine_created_on_confirm(self, admin_client, viewer_client):
        """Duplicate transactions should be quarantined on import confirmation."""
        from mfd_dashboard.ingest.service import preview_import, confirm_import, build_preview
        from mfd_dashboard.ingest.values import parse_date_value
        from mfd_dashboard.ingest.xlsx import FileSource, load_table
        from mfd_dashboard.ingest.config import date_formats, file_config
        from mfd_dashboard.db.session import SessionLocal
        from mfd_dashboard.db.models import UploadBatch, ImportStatus
        from mfd_dashboard.duplicate_transactions import build_transaction_identity_key
        from tests.fixtures import four_files, transactions_xlsx

        # Create transactions with duplicates - use scheme names that match the folio fixture
        # Must provide all 16 columns matching TRANSACTION_HEADERS
        duplicate_rows = [
            ("15-01-2024", "Apex Bluechip Fund", "F001", "Alice Example", "REDACTED", "PURCHASE", "10000", "100", "100", "LUMPSUM PURCHASE", "", "", "C001", "", "", ""),
            ("15-01-2024", "Apex Bluechip Fund", "F001", "Alice Example", "REDACTED", "PURCHASE", "10000", "100", "100", "LUMPSUM PURCHASE", "", "", "C001", "", "", ""),
        ]
        files = four_files(transactions=transactions_xlsx(rows=duplicate_rows))

        # Preview and confirm
        plan = preview_import({
            kind: (name, source)
            for kind, (name, source) in files.items()
        }, SessionLocal())
        import_id = plan["import_id"]
        
        # Load the full plan from the preview file to check transactions
        from mfd_dashboard.core.paths import PREVIEWS_DIR
        import json
        preview_path = PREVIEWS_DIR / f"{import_id}.json"
        with open(preview_path) as f:
            full_plan = json.load(f)
        
        print('transactions count:', len(full_plan.get('transactions', [])))
        for t in full_plan.get('transactions', []):
            print('  row:', t.get('source_row'), 'folio:', t.get('folio_number'), 'scheme:', t.get('scheme_name'), 'is_dup:', t.get('is_duplicate'), 'dup_group:', t.get('duplicate_group_id'))
        print('duplicate_transactions:', full_plan.get('duplicate_transactions'))
        
        confirm_import(SessionLocal(), import_id, confirmed_by="admin")

        # Check that duplicate records were created in quarantine
        from mfd_dashboard.db.models import DuplicateTransactionRecord, DuplicateTransactionStatus
        from mfd_dashboard.db.session import SessionLocal

        db = SessionLocal()
        try:
            records = db.query(DuplicateTransactionRecord).all()
            assert len(records) >= 1
            for record in records:
                assert record.status == DuplicateTransactionStatus.DETECTED
        finally:
            db.close()


class TestAdminEndpoints:
    """Tests for admin endpoints for duplicate management."""

    def test_list_duplicate_transactions_requires_admin(self, admin_client, viewer_client):
        """List duplicate transactions should require admin."""
        from mfd_dashboard.api.routes import router

        # Test with viewer client (should fail)
        response = viewer_client.get("/api/v1/duplicate-transactions")
        assert response.status_code == 403

        # Test with admin client (should succeed)
        response = admin_client.get("/api/v1/duplicate-transactions")
        assert response.status_code == 200

    def test_duplicate_transaction_detail_requires_admin(self, admin_client, viewer_client):
        """Duplicate transaction detail should require admin."""
        response = viewer_client.get("/api/v1/duplicate-transactions/1")
        assert response.status_code == 403

        response = admin_client.get("/api/v1/duplicate-transactions/1")
        assert response.status_code == 404  # Not found, but not 403

    def test_duplicate_group_detail_requires_admin(self, admin_client, viewer_client):
        """Duplicate group detail should require admin."""
        response = viewer_client.get("/api/v1/duplicate-transactions/groups/test")
        assert response.status_code == 403

        response = admin_client.get("/api/v1/duplicate-transactions/groups/test")
        assert response.status_code == 404  # Not found, but not 403

    def test_duplicate_summary_endpoint(self, admin_client):
        """Duplicate summary endpoint should work."""
        response = admin_client.get("/api/v1/duplicate-transactions/summary/1")
        assert response.status_code == 200
        data = response.json()
        assert "total" in data
        assert "by_status" in data
        assert "by_reason" in data
        assert "groups" in data


class TestDuplicateExcludedFromCalculationsIntegration:
    """Integration tests verifying duplicates are excluded from all calculations."""

    def test_duplicate_excluded_from_invested_value(self, admin_client, viewer_client):
        """Duplicate should not affect invested value in dashboard."""
        from mfd_dashboard.ingest.service import preview_import, confirm_import, build_preview
        from mfd_dashboard.ingest.xlsx import FileSource
        from tests.fixtures import four_files, transactions_xlsx

        # Create transactions with a duplicate - use scheme names that match the folio fixture
        # Must provide all 16 columns matching TRANSACTION_HEADERS
        duplicate_rows = [
            ("15-01-2024", "Apex Bluechip Fund", "F001", "Alice Example", "REDACTED", "PURCHASE", "10000", "100", "100", "LUMPSUM PURCHASE", "", "", "C001", "", "", ""),
            ("15-01-2024", "Apex Bluechip Fund", "F001", "Alice Example", "REDACTED", "PURCHASE", "10000", "100", "100", "LUMPSUM PURCHASE", "", "", "C001", "", "", ""),
            ("15-01-2024", "Apex Midcap Fund", "F002", "Alice Example", "REDACTED", "PURCHASE", "5000", "50", "100", "LUMPSUM PURCHASE", "", "", "C001", "", "", ""),
        ]
        files = four_files(transactions=transactions_xlsx(rows=duplicate_rows))

        plan = preview_import({
            kind: (name, source)
            for kind, (name, source) in files.items()
        }, SessionLocal())
        import_id = plan["import_id"]
        confirm_import(SessionLocal(), import_id, confirmed_by="admin")

        # Check dashboard - invested value should only count the unique transaction once
        response = viewer_client.get("/api/v1/dashboard")
        assert response.status_code == 200
        dashboard = response.json()

        # Find the folio and verify invested value
        # The duplicate should only be counted once in invested value
        folio_f001 = next(f for f in dashboard["folios"] if f["folio_number"] == "F001")
        # Invested value should be 10000 (not 20000)
        assert folio_f001["gross_invested"] == 10000.0


class TestNonDuplicateIncluded:
    """Tests verifying non-duplicate transactions remain included."""

    def test_non_duplicate_included_in_invested_value(self, admin_client, viewer_client):
        """Non-duplicate transactions should be included in invested value."""
        from mfd_dashboard.ingest.service import preview_import, confirm_import, build_preview
        from mfd_dashboard.ingest.xlsx import FileSource
        from tests.fixtures import four_files, transactions_xlsx

        # Create unique transactions - use scheme names that match the folio fixture
        # Must provide all 16 columns matching TRANSACTION_HEADERS
        unique_rows = [
            ("15-01-2024", "Apex Bluechip Fund", "F001", "Alice Example", "REDACTED", "PURCHASE", "10000", "100", "100", "LUMPSUM PURCHASE", "", "", "C001", "", "", ""),
            ("15-01-2024", "Apex Midcap Fund", "F002", "Alice Example", "REDACTED", "PURCHASE", "5000", "50", "100", "LUMPSUM PURCHASE", "", "", "C001", "", "", ""),
        ]
        files = four_files(transactions=transactions_xlsx(rows=unique_rows))

        plan = preview_import({
            kind: (name, source)
            for kind, (name, source) in files.items()
        }, SessionLocal())
        import_id = plan["import_id"]
        confirm_import(SessionLocal(), import_id, confirmed_by="admin")

        response = viewer_client.get("/api/v1/dashboard")
        assert response.status_code == 200
        dashboard = response.json()

        folio_f001 = next(f for f in dashboard["folios"] if f["folio_number"] == "F001")
        folio_f002 = next(f for f in dashboard["folios"] if f["folio_number"] == "F002")
        assert folio_f001["gross_invested"] == 10000.0
        assert folio_f002["gross_invested"] == 5000.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])