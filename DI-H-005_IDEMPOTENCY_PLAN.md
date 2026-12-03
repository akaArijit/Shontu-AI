# DI-H-005: Import Idempotency and Replay Safety - Implementation Plan

## Current Replay Risks

### 1. Idempotency Key Issues
- Current key: `import_id` + `status` (unique constraint)
- Problem: `status` can change, import_id is already unique
- No file checksum verification on retry

### 2. API Response Contract Gaps
- Current: 200 (success), 409 (conflict/already confirmed), 404 (not found), 422 (validation failed)
- Missing: ALREADY_CONFIRMED, CONFLICT, EXPIRED, CANCELLED, FAILED, VALIDATION_FAILED distinction

### 3. Race Conditions
- `with_for_update()` on batch lookup but not on archive creation
- Archive creation happens AFTER batch creation - if it fails, inconsistent state
- Snapshot replacement (`_clear_snapshot`) is not atomic with archive creation

### 4. State Transitions Not Fully Protected
- EXPIRED/CANCELLED imports can potentially be replayed
- FAILED imports can be retried but partial data cleanup may be incomplete
- No explicit CANCELLED state handling

### 5. Database Constraints
- Unique constraint on `(import_id, status)` - should be on `import_id` alone
- No unique constraint on archive per superseded batch
- No unique constraint on active snapshot per report date

## New Idempotency Design

### Idempotency Key
```python
idempotency_key = {
    "import_id": import_id,           # Primary key from preview
    "client_hash": files["clients"]["sha256"],
    "folios_hash": files["folios"]["sha256"],
    "portfolio_hash": files["portfolio"]["sha256"],
    "transaction_hash": files["transactions"]["sha256"] if transactions else None,
    "report_date": plan["report_date"],
}
```

### State Machine
```
PREVIEW 
  -> CONFIRMED (success)
  -> FAILED (validation failed)
  -> EXPIRED (7 days elapsed)
  -> CANCELLED (explicitly cancelled by user)

FAILED
  -> CONFIRMED (retry allowed, clears partial data)
  -> FAILED (retry failed again)

EXPIRED/CANCELLED
  -> Terminal states, cannot transition
```

### API Response Contract
| Status Code | Response Body | Meaning |
|-------------|---------------|---------|
| 200 | `{status: "SUCCESS", batch_id, import_id, ...}` | First confirmation successful |
| 200 | `{status: "ALREADY_CONFIRMED", batch_id, import_id, ...}` | Already confirmed, safe to retry |
| 409 | `{status: "CONFLICT", message}` | Different import with same ID (should not happen) |
| 410 | `{status: "EXPIRED", message}` | Preview expired (>7 days) |
| 410 | `{status: "CANCELLED", message}` | Explicitly cancelled |
| 400 | `{status: "FAILED", message, attempt_count}` | Confirmation failed, can retry |
| 422 | `{status: "VALIDATION_FAILED", errors: [...]}` | Preview has validation errors |

## Database Constraints & Indexes

### 1. UploadBatch
- `import_id` - already UNIQUE ✓
- Add `cancelled_at` field for CANCELLED state
- Add `idempotency_key_hash` field (SHA256 of idempotency key)
- Unique constraint on `idempotency_key_hash` (prevents replay with different files)

### 2. Active Snapshot
- Only one batch can be CONFIRMED at a time
- Partial index: `WHERE import_status = 'confirmed'` on `report_date`

### 3. ImportArchive
- Unique constraint: `(original_batch_id, superseded_by_batch_id)`
- Archive creation must be in same transaction as snapshot replacement

## Files to Modify

1. `src/mfd_dashboard/db/models.py` - Add fields and constraints
2. `src/mfd_dashboard/ingest/service.py` - Core idempotency logic
3. `src/mfd_dashboard/api/routes.py` - API response contract
4. `src/mfd_dashboard/import_archive.py` - Atomic archive + snapshot
5. `tests/test_idempotency.py` - New test file

## Implementation Steps

### Phase 1: Database Model Changes
1. Add `idempotency_key_hash`, `cancelled_at` to UploadBatch
2. Update unique constraints
3. Add partial index for active snapshot

### Phase 2: Core Idempotency Logic
1. Compute idempotency key from file checksums
4. Update `_get_or_create_batch_for_confirm` to use idempotency key
5. Handle all state transitions properly

### Phase 3: Atomic Snapshot Replacement
1. Combine archive creation + snapshot clearing + data insertion in single transaction
2. Use savepoints for partial rollback

### Phase 4: API Response Contract
1. Update `import_confirm` endpoint
2. Return proper status codes and response bodies

### Phase 5: Tests
1. Add comprehensive idempotency tests
2. Test all state transitions
3. Test concurrent confirmations

## Test Coverage Requirements

### Idempotency Tests
- First confirmation succeeds → SUCCESS
- Second confirmation of same import → ALREADY_CONFIRMED
- Concurrent confirmation of same import → serialized, one succeeds
- Failed confirmation can be retried safely → FAILED → SUCCESS
- Cancelled confirmation cannot be replayed → CANCELLED
- Expired confirmation cannot be replayed → EXPIRED
- Archive created only once per replacement
- Snapshot replaced only once
- Transaction count stable after replay
- Financial calculations stable after replay

### Concurrency Tests
- Two simultaneous confirmations of same import
- Confirmations of different imports in parallel

## Remaining Concurrency Risks (After Implementation)

1. **Preview creation** - not idempotent, but that's acceptable (preview is read-only)
2. **Long-running confirmations** - row lock held during entire process; consider timeout
3. **Deadlocks** - consistent lock ordering prevents most cases
4. **Network partitions** - client should implement retry with exponential backoff