"""Duplicate transaction detection and prevention service.

This module provides:
- Deterministic transaction identity key generation
- Duplicate detection within a single import
- Duplicate detection across multiple files in the same import
- Duplicate detection against existing snapshot transactions
- Quarantine workflow for duplicate transactions
- Admin API endpoints for duplicate management
"""

from __future__ import annotations

import json
from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Any

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from mfd_dashboard.db.models import (
    DuplicateTransactionStatus,
    DuplicateTransactionReason,
    DuplicateTransactionGroup,
    DuplicateTransactionRecord,
    DuplicateTransactionReport,
    UploadBatch,
    Transaction,
    Folio,
    Client,
    Scheme,
)
from mfd_dashboard.ingest.values import (
    normalize_folio,
    key_for_name,
    normalize_header,
    parse_date_value,
    parse_decimal,
    normalize_code,
    clean_text,
)


def normalize_amount(amount: Decimal | str | None) -> Decimal | None:
    """Normalize amount to a standard decimal representation."""
    if amount is None or amount == "":
        return None
    try:
        return Decimal(str(amount)).quantize(Decimal("0.01"))
    except Exception:
        return None


def normalize_date(date_val: date | str | None) -> date | None:
    """Normalize date to a standard date object."""
    if date_val is None:
        return None
    if isinstance(date_val, date):
        return date_val
    if isinstance(date_val, str):
        try:
            parsed_date, _, _ = parse_date_value(date_val, formats=["%d-%m-%Y", "%d/%m/%Y", "%Y-%m-%d"])
            return parsed_date
        except Exception:
            return None
    return None


def normalize_folio_number(folio: str | None) -> str | None:
    """Normalize folio number by removing spaces and special characters."""
    if not folio:
        return None
    return normalize_folio(folio)


def normalize_scheme_name(scheme: str | None) -> str | None:
    """Normalize scheme name using the existing key_for_name function."""
    if not scheme:
        return None
    return key_for_name(scheme)


def normalize_client_identifier(client_id: str | None) -> str | None:
    """Normalize client identifier (iwell_code, app_code, etc.)."""
    if not client_id:
        return None
    return normalize_code(client_id)


def build_transaction_identity_key(
    *,
    client_identifier: str | None,
    folio_number: str | None,
    scheme_name: str | None,
    transaction_type: str | None,
    transaction_date: date | str | None,
    amount: Decimal | str | None,
    units: Decimal | str | None = None,
    source_scheme_name: str | None = None,
    target_scheme_name: str | None = None,
) -> str:
    """Build a deterministic transaction identity key from normalized values.
    
    This key is used to detect duplicate transactions across files, imports,
    and against existing snapshots.
    
    The key components are normalized to handle formatting differences.
    """
    parts = []
    
    # Normalize client identifier
    norm_client = normalize_client_identifier(client_identifier)
    if norm_client:
        parts.append(f"client:{norm_client}")
    
    # Normalize folio number
    norm_folio = normalize_folio_number(folio_number)
    if norm_folio:
        parts.append(f"folio:{norm_folio}")
    
    # Normalize scheme name
    norm_scheme = normalize_scheme_name(scheme_name)
    if norm_scheme:
        parts.append(f"scheme:{norm_scheme}")
    
    # Normalize source scheme (for switch transactions)
    norm_source_scheme = normalize_scheme_name(source_scheme_name)
    if norm_source_scheme:
        parts.append(f"src_scheme:{norm_source_scheme}")
    
    # Normalize target scheme (for switch transactions)
    norm_target_scheme = normalize_scheme_name(target_scheme_name)
    if norm_target_scheme:
        parts.append(f"tgt_scheme:{norm_target_scheme}")
    
    # Transaction type
    if transaction_type:
        parts.append(f"type:{transaction_type.lower()}")
    
    # Transaction date (normalized to ISO format)
    norm_date = normalize_date(transaction_date)
    if norm_date:
        parts.append(f"date:{norm_date.isoformat()}")
    
    # Normalized amount
    norm_amount = normalize_amount(amount)
    if norm_amount is not None:
        parts.append(f"amount:{norm_amount}")
    
    # Units (where available)
    if units is not None:
        try:
            norm_units = Decimal(str(units)).quantize(Decimal("0.0001"))
            parts.append(f"units:{norm_units}")
        except Exception:
            pass
    
    return "|".join(parts)


def detect_duplicates_in_import(
    transaction_rows: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """
    Detect duplicate transactions within a single import.
    
    Returns:
        - Updated transaction rows with duplicate flags
        - List of duplicate group records for quarantine
    """
    # Build identity keys for all transactions
    identity_map: dict[str, list[int]] = {}  # identity_key -> list of row indices
    
    for idx, row in enumerate(transaction_rows):
        # Extract relevant fields
        client_identifier = (
            row.get("iwell_code") 
            or row.get("iwell_code_2") 
            or row.get("app_code") 
            or row.get("client_name")
        )
        folio_number = row.get("folio_number") or row.get("source_folio_number")
        scheme_name = row.get("scheme_name")
        transaction_type = row.get("transaction_type")
        transaction_date = row.get("transaction_date")
        amount = row.get("amount")
        units = row.get("units")
        source_scheme_name = row.get("source_scheme_name")
        target_scheme_name = row.get("target_scheme_name")
        
        identity_key = build_transaction_identity_key(
            client_identifier=client_identifier,
            folio_number=folio_number,
            scheme_name=scheme_name,
            transaction_type=transaction_type,
            transaction_date=transaction_date,
            amount=amount,
            units=units,
            source_scheme_name=source_scheme_name,
            target_scheme_name=target_scheme_name,
        )
        
        row["identity_key"] = identity_key
        if identity_key not in identity_map:
            identity_map[identity_key] = []
        identity_map[identity_key].append(idx)
    
    # Identify duplicates
    duplicate_groups = []
    for identity_key, indices in identity_map.items():
        if len(indices) > 1:
            # This is a duplicate group
            group_id = f"DUP-{hash(identity_key) & 0x7FFFFFFF:08x}"
            for i, idx in enumerate(indices):
                transaction_rows[idx]["is_duplicate"] = True
                transaction_rows[idx]["duplicate_group_id"] = group_id
                transaction_rows[idx]["duplicate_ordinal"] = i + 1
                transaction_rows[idx]["duplicate_group_size"] = len(indices)
            
            duplicate_groups.append({
                "group_id": group_id,
                "identity_key": identity_key,
                "transaction_indices": indices,
                "size": len(indices),
                "representative_row": transaction_rows[indices[0]],
            })
    
    return transaction_rows, duplicate_groups


def detect_duplicates_against_existing(
    db: Session,
    transaction_rows: list[dict[str, Any]],
    batch_id: int | None = None,
) -> list[dict[str, Any]]:
    """
    Detect duplicate transactions against existing transactions in the database.
    
    Checks against confirmed transactions in the current snapshot.
    """
    # Build identity keys for new transactions
    new_keys = {}
    for idx, row in enumerate(transaction_rows):
        identity_key = row.get("identity_key")
        if identity_key:
            new_keys[identity_key] = idx
    
    if not new_keys:
        return transaction_rows
    
    # Query existing transactions
    stmt = select(Transaction).where(Transaction.batch_id.in_(
        select(UploadBatch.id).where(UploadBatch.import_status == "confirmed")
    ))
    
    # If batch_id provided, also exclude transactions from the same batch
    if batch_id is not None:
        stmt = stmt.where(Transaction.batch_id != batch_id)
    
    existing_transactions = db.execute(stmt).scalars().all()
    
    # Build identity keys for existing transactions
    existing_keys = set()
    for txn in existing_transactions:
        # Extract client identifier
        client_identifier = txn.source_iwell_code or txn.source_client_name
        if txn.folio:
            folio_number = txn.folio.folio_number
            scheme_name = txn.folio.scheme.name if txn.folio.scheme else None
        else:
            folio_number = txn.normalized_folio_number
            scheme_name = txn.scheme.name if txn.scheme else None
        
        existing_key = build_transaction_identity_key(
            client_identifier=client_identifier,
            folio_number=folio_number,
            scheme_name=scheme_name,
            transaction_type=txn.transaction_type,
            transaction_date=txn.transaction_date,
            amount=txn.amount,
            units=txn.units,
            source_scheme_name=txn.source_scheme_name,
            target_scheme_name=txn.target_scheme_name,
        )
        existing_keys.add(existing_key)
    
    # Check for matches
    duplicates_found = []
    for identity_key, idx in new_keys.items():
        if identity_key in existing_keys:
            transaction_rows[idx]["is_duplicate"] = True
            transaction_rows[idx]["duplicate_group_id"] = f"EXISTING-{hash(identity_key) & 0x7FFFFFFF:08x}"
            transaction_rows[idx]["duplicate_ordinal"] = 1
            transaction_rows[idx]["duplicate_group_size"] = 2
            transaction_rows[idx]["duplicate_against_existing"] = True
            duplicates_found.append({
                "identity_key": identity_key,
                "new_row_index": idx,
                "existing_match": True,
            })
    
    return transaction_rows


def check_can_confirm_with_duplicates(
    transaction_rows: list[dict[str, Any]],
    allow_quarantine: bool = True,
) -> tuple[bool, str | None, list[dict[str, Any]]]:
    """
    Check if import can be confirmed given duplicate transactions.
    
    Returns:
        (can_confirm, error_message, duplicate_groups)
    """
    duplicates = []
    for row in transaction_rows:
        if row.get("is_duplicate"):
            duplicates.append({
                "source_row": row.get("source_row"),
                "source_folio_number": row.get("source_folio_number") or row.get("folio_number"),
                "scheme_name": row.get("scheme_name"),
                "transaction_type": row.get("transaction_type"),
                "transaction_date": row.get("transaction_date"),
                "amount": row.get("amount"),
                "identity_key": row.get("identity_key"),
                "duplicate_group_id": row.get("duplicate_group_id"),
                "duplicate_ordinal": row.get("duplicate_ordinal"),
                "duplicate_group_size": row.get("duplicate_group_size"),
                "duplicate_against_existing": row.get("duplicate_against_existing", False),
            })
    
    if not duplicates:
        return True, None, []
    
    if allow_quarantine:
        # Can confirm with quarantine
        return True, None, duplicates
    else:
        # Block confirmation
        error_msg = (
            f"Cannot confirm import: {len(duplicates)} duplicate transaction(s) detected. "
            "Either resolve the duplicates or enable quarantine workflow."
        )
        return False, error_msg, duplicates


def create_duplicate_quarantine_records(
    db: Session,
    batch_id: int,
    duplicate_groups: list[dict[str, Any]],
    transaction_rows: list[dict[str, Any]],
) -> list:
    """Create DuplicateTransactionRecord objects for database insertion."""
    from mfd_dashboard.db.models import DuplicateTransactionRecord, DuplicateTransactionReason
    
    records = []
    for group in duplicate_groups:
        group_id = group["group_id"]
        for ordinal, row_idx in enumerate(group["transaction_indices"]):
            row = transaction_rows[row_idx]
            is_existing = row.get("duplicate_against_existing", False)
            
            if is_existing:
                reason = DuplicateTransactionReason.DUPLICATE_AGAINST_EXISTING_SNAPSHOT
            elif ordinal == 0:
                reason = DuplicateTransactionReason.DUPLICATE_WITHIN_IMPORT
            else:
                reason = DuplicateTransactionReason.DUPLICATE_WITHIN_IMPORT
            
            record = DuplicateTransactionRecord(
                batch_id=batch_id,
                group_id=group_id,
                source_row=row.get("source_row"),
                source_folio_number=row.get("source_folio_number") or row.get("folio_number"),
                normalized_folio_number=normalize_folio(row.get("source_folio_number") or row.get("folio_number") or ""),
                scheme_name=row.get("scheme_name"),
                transaction_type_raw=row.get("transaction_type_raw"),
                transaction_type=row.get("transaction_type"),
                transaction_date=normalize_date(row.get("transaction_date")),
                amount=parse_decimal(row.get("amount")),
                units=parse_decimal(row.get("units")),
                nav=parse_decimal(row.get("nav")),
                source_scheme_name=row.get("source_scheme_name"),
                target_scheme_name=row.get("target_scheme_name"),
                description=row.get("description"),
                source_iwell_code=row.get("iwell_code"),
                source_client_name=row.get("client_name"),
                identity_key=row.get("identity_key"),
                ordinal_in_group=ordinal + 1,
                group_size=group["size"],
                reason=reason,
                status=DuplicateTransactionStatus.DETECTED,
                source_file=row.get("source_file", "transactions"),
            )
            records.append(record)
    
    return records


def get_duplicate_summary_for_batch(db: Session, batch_id: int) -> dict[str, Any]:
    """Get summary statistics for duplicate transactions in a batch."""
    from mfd_dashboard.db.models import (
        DuplicateTransactionRecord, 
        DuplicateTransactionStatus, 
        DuplicateTransactionReason
    )
    
    stmt = select(DuplicateTransactionRecord).where(
        DuplicateTransactionRecord.batch_id == batch_id
    )
    records = db.execute(stmt).scalars().all()
    
    if not records:
        return {
            "total": 0,
            "by_status": {},
            "by_reason": {},
            "groups": 0,
        }
    
    # Group by group_id
    groups = {}
    for record in records:
        if record.group_id not in groups:
            groups[record.group_id] = {
                "group_id": record.group_id,
                "size": 0,
                "records": [],
            }
        groups[record.group_id]["size"] += 1
        groups[record.group_id]["records"].append(record)
    
    by_status = {}
    by_reason = {}
    for record in records:
        status_key = record.status.value
        by_status[status_key] = by_status.get(status_key, 0) + 1
        reason_key = record.reason.value
        by_reason[reason_key] = by_reason.get(reason_key, 0) + 1
    
    return {
        "total": len(records),
        "by_status": by_status,
        "by_reason": by_reason,
        "groups": len(groups),
        "group_details": [
            {
                "group_id": g["group_id"],
                "size": g["size"],
                "representative": g["records"][0].to_dict() if g["records"] else None,
            }
            for g in groups.values()
        ],
    }


def resolve_duplicate_group(
    db: Session,
    group_id: str,
    action: str,
    user_id: int,
    note: str | None = None,
) -> bool:
    """Resolve a duplicate group (keep first, release, etc.)."""
    from mfd_dashboard.db.models import DuplicateTransactionRecord, DuplicateTransactionStatus
    
    stmt = select(DuplicateTransactionRecord).where(
        DuplicateTransactionRecord.group_id == group_id
    )
    records = db.execute(stmt).scalars().all()
    
    if not records:
        return False
    
    now = datetime.now(timezone.utc)
    
    if action == "keep_first":
        # Keep the first ordinal, quarantine the rest
        for record in records:
            if record.ordinal_in_group == 1:
                record.status = DuplicateTransactionStatus.RESOLVED
            else:
                record.status = DuplicateTransactionStatus.QUARANTINED
            record.resolved_at = now
            record.resolved_by_user_id = user_id
            if note:
                record.resolution_note = note
    elif action == "release_all":
        # Release all (business decision to allow duplicates)
        for record in records:
            record.status = DuplicateTransactionStatus.RELEASED
            record.resolved_at = now
            record.resolved_by_user_id = user_id
            if note:
                record.resolution_note = note
    elif action == "archive":
        # Archive the group
        for record in records:
            record.status = DuplicateTransactionStatus.ARCHIVED
            record.resolved_at = now
            record.resolved_by_user_id = user_id
            if note:
                record.resolution_note = note
    else:
        return False
    
    db.commit()
    return True


# Import date_formats from config
from mfd_dashboard.ingest.config import date_formats