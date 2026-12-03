# DI-H-004: Transaction Source-Row Traceability Implementation Plan

## Current Traceability Gaps Analysis

### Transaction Model (src/mfd_dashboard/db/models.py:353-402)
**Currently has:**
- `batch_id` → UploadBatch
- `source_row` (int)
- `source_folio_number` (str)
- `normalized_folio_number` (str)
- `source_iwell_code` (str)
- `source_client_name` (str)
- `match_status` (str)
- `created_at` (datetime)

**Missing (to be added):**
- `source_file` (str) - "clients", "folios", "portfolio", "transactions"
- `source_sheet_name` (str | None) - Excel sheet name
- `import_id` (str) - from UploadBatch.import_id (denormalized for query performance)
- `uploaded_at` (datetime) - from UploadBatch.uploaded_at
- `confirmed_at` (datetime) - from UploadBatch.confirmed_at
- `file_checksum` (str) - from UploadBatch.transaction_hash
- `original_row_hash` (str) - SHA256 of original raw row data
- `transaction_identity_key` (str) - computed identity key for duplicate detection
- `duplicate_group_id` (str | None) - link to DuplicateTransactionGroup
- `duplicate_ordinal` (int | None) - position in duplicate group
- `duplicate_status` (str | None) - detected/quarantined/resolved/released/archived
- `orphan_reason` (str | None) - from OrphanTransactionReason enum
- `orphan_status` (str | None) - from OrphanTransactionStatus enum
- `validation_errors` (str | None) - JSON array of validation issues
- `quarantine_status` (str | None) - detected/quarantined/resolved/released/archived
- `resolution_action` (str | None) - keep_first, release_all, archive, etc.
- `resolved_by_user_id` (int | None) - FK to User
- `resolution_timestamp` (datetime | None)

### DuplicateTransactionGroup Model (src/mfd_dashboard/db/models.py:755-803)
**Currently has:** Good traceability
**To add:**
- `resolution_action` (str | None) - keep_first, release_all, archive
- `retained_source_row` (int | None) - source_row of retained transaction

### DuplicateTransactionRecord Model (src/mfd_dashboard/db/models.py:806-914)
**Currently has:** Excellent traceability - has most required fields
**No changes needed**

### QuarantinedTransaction Model (src/mfd_dashboard/db/models.py:963-1084)
**Currently has:** Excellent traceability - has most required fields
**No changes needed**

### UploadBatch Model (src/mfd_dashboard/db/models.py:47-133)
**Currently has:** Good traceability with file names, hashes, timestamps

---

## Implementation Plan

### Phase 1: Database Model Extensions (models.py)
1. Add missing traceability columns to `Transaction` model
2. Add `resolution_action` and `retained_source_row` to `DuplicateTransactionGroup`
3. Create migration (Alembic) - but since we use create_all, just update models

### Phase 2: Ingestion Pipeline Updates (ingest/service.py)
1. Populate new traceability fields during `_build_plan`
2. Populate new traceability fields during `confirm_import`
3. Compute and store `original_row_hash` for each transaction
4. Compute and store `transaction_identity_key` for each transaction
5. Ensure `source_file` is set to "transactions" for all transactions
6. Propagate `import_id`, `uploaded_at`, `confirmed_at`, `file_checksum` from UploadBatch

### Phase 3: Duplicate/Orphan Integration (duplicate_transactions.py, orphan_transactions.py)
1. Update `create_duplicate_quarantine_records` to populate new Transaction fields
2. Update `create_quarantine_records` to populate new Transaction fields
3. Ensure duplicate group resolution populates `resolution_action` and `retained_source_row`

### Phase 4: Admin Traceability API Endpoints (api/routes.py)
New admin-only endpoints:
- `GET /api/v1/traceability/batches` - List import batches with traceability summary
- `GET /api/v1/traceability/batches/{batch_id}/transactions` - List transactions by batch with filters
- `GET /api/v1/traceability/transactions/{transaction_id}` - Get full traceability for a transaction
- `GET /api/v1/traceability/batches/{batch_id}/source-files` - List source files for a batch
- `GET /api/v1/traceability/batches/{batch_id}/source-files/{file_name}/rows` - List source rows for a file
- `GET /api/v1/traceability/batches/{batch_id}/duplicate-groups` - List duplicate groups for a batch
- `GET /api/v1/traceability/batches/{batch_id}/orphan-reports` - List orphan reports for a batch
- `GET /api/v1/traceability/duplicate-groups/{group_id}` - Get duplicate group with all records
- `GET /api/v1/traceability/orphan-reports/{report_id}` - Get orphan report with details

### Phase 5: Masking Integration (masking.py)
1. Ensure all new traceability fields are properly masked in API responses
2. Add new fields to `SENSITIVE_OUTPUT_FIELDS` where appropriate

### Phase 6: Tests (tests/test_traceability.py)
Comprehensive test coverage for all 16 test cases specified in requirements.

### Phase 7: Full Test Suite Verification
Run all 256 tests to ensure no regressions.

---

## Files to Modify

1. `src/mfd_dashboard/db/models.py` - Add traceability columns to Transaction, DuplicateTransactionGroup
2. `src/mfd_dashboard/ingest/service.py` - Populate traceability during import
3. `src/mfd_dashboard/duplicate_transactions.py` - Update quarantine record creation
4. `src/mfd_dashboard/orphan_transactions.py` - Update quarantine record creation
5. `src/mfd_dashboard/api/routes.py` - Add admin traceability endpoints
6. `src/mfd_dashboard/masking.py` - Add masking for new fields
7. `tests/test_traceability.py` - New test file (or add to existing)

---

## Authorization Rules
- All traceability endpoints: Admin only (require_admin)
- Viewer users: 403 Forbidden
- Unauthenticated: 401 Unauthorized
- Masking: All responses go through mask_api_response with mask_sensitive=True by default
- Detail endpoints: mask_sensitive=False but still pseudonymize client/folio/identifiers

---

## System Lock Status
✅ System remains LOCKED for import throughout implementation
- No data modifications
- No import previews
- No import confirmations
- No mapping changes
- No TRI history changes
- No benchmark mapping changes
- No UI changes