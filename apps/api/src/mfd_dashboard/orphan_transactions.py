"""Orphan transaction detection, quarantine, and resolution service.

This module provides:
- Detection of orphan transactions during import preview
- Quarantine workflow for transactions that cannot be linked to valid folios/clients
- Resolution workflow for admins to review and resolve orphan transactions
- API endpoints for admin management of quarantined transactions
- Integration with import confirmation to block or quarantine orphans
"""

from __future__ import annotations

import json
from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Any

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from mfd_dashboard.db.models import (
    OrphanTransactionStatus,
    OrphanTransactionReason,
    QuarantinedTransaction,
    OrphanTransactionReport,
    UploadBatch,
    ImportStatus,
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
)
from mfd_dashboard.ingest.values import clean_text, normalize_code, key_for_name as key_for_name_fn


def detect_orphan_transactions(
    db: Session,
    transaction_rows: list[dict[str, Any]],
    folios: list[dict[str, Any]],
    clients: list,  # List of ParsedClient dataclass objects
    schemes: dict[str, dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[QuarantinedTransaction]]:
    """
    Detect orphan transactions in the parsed transaction rows.
    
    Returns:
        - List of transaction rows with updated match_status
        - List of QuarantinedTransaction objects ready for database insertion
    """
    # Build lookup structures
    folio_by_key = {}
    folios_by_number = {}
    for idx, folio in enumerate(folios):
        key = (folio["normalized_folio_number"], folio["scheme_key"])
        folio_by_key[key] = idx
    
    # Build client lookup
    code_index = {}
    name_index = {}
    for idx, client in enumerate(clients):
        for id_type, value in [
            ("iwell_code", client.iwell_code),
            ("iwell_code_2", client.iwell_code_2),
            ("app_code", client.app_code),
            ("name", client.name),
        ]:
            if value:
                normalized = normalize_code(value) if id_type != "name" else key_for_name_fn(value)
                if normalized:
                    if id_type == "name":
                        name_index.setdefault(normalized, []).append(idx)
                    else:
                        code_index.setdefault((id_type, normalized), []).append(idx)
    
    quarantined = []
    updated_rows = []
    
    for idx, row in enumerate(transaction_rows):
        match_status = row.get("match_status", "matched")
        reason = None
        reason_detail = None
        reason_enum = None
        
        # Check for missing folio number
        if not row.get("source_folio_number") and not row.get("normalized_folio_number"):
            match_status = "MISSING_FOLIO_NUMBER"
            reason = OrphanTransactionReason.MISSING_FOLIO_NUMBER
            reason_detail = "Transaction has no folio number"
        
        # Check for missing scheme name
        elif not row.get("scheme_name"):
            match_status = "MISSING_SCHEME"
            reason = OrphanTransactionReason.MISSING_SCHEME
            reason_detail = "Transaction has no scheme name"
        
        else:
            # Try to match folio
            normalized_number = normalize_folio(row.get("source_folio_number") or "")
            scheme_key = key_for_name_fn(row.get("scheme_name") or "")
            folio_idx = None
            
            folio_key = (normalized_number, scheme_key)
            # Build a set of (normalized_folio_number, scheme_key) tuples for O(1) lookup
            folio_keys = {(f["normalized_folio_number"], f["scheme_key"]) for f in folios}
            if folio_key in folio_keys:
                # Find matching folio
                for f_idx, f in enumerate(folios):
                    if f["normalized_folio_number"] == normalized_number and f["scheme_key"] == scheme_key:
                        folio_idx = f_idx
                        break
            
            if folio_idx is None:
                # Check if folio exists with different scheme
                number_matches = [i for i, f in enumerate(folios) if f["normalized_folio_number"] == normalized_number]
                if number_matches:
                    match_status = "SCHEME_MISMATCH"
                    reason = OrphanTransactionReason.SCHEME_MISMATCH
                    reason_detail = f"Folio {normalized_number} found but scheme mismatch"
                else:
                    match_status = "FOLIO_NOT_FOUND"
                    reason = OrphanTransactionReason.FOLIO_NOT_FOUND
                    reason_detail = f"Folio {normalized_number} not found in Folios export"
            else:
                # Folio found, check client match
                folio = folios[folio_idx]
                folio_client_ref = folio.get("client_ref")
                
                # Match client for transaction using the same logic as _match_client
                transaction_client_ref = None
                transaction_client_note = None
                for identifier_type, value in (
                    ("iwell_code", row.get("iwell_code")),
                    ("iwell_code_2", row.get("iwell_code_2")),
                    ("app_code", row.get("app_code")),
                ):
                    if not value:
                        continue
                    normalized = normalize_code(value)
                    matches = code_index.get((identifier_type, normalized), [])
                    if len(matches) == 1:
                        transaction_client_ref = matches[0]
                        break
                    if len(matches) > 1:
                        transaction_client_ref = None
                        transaction_client_note = f"{identifier_type} matches more than one client in Client Details."
                        break
                
                if transaction_client_ref is None:
                    client_name = row.get("client_name")
                    if client_name:
                        normalized = key_for_name_fn(client_name)
                        matches = name_index.get(normalized, [])
                        if len(matches) == 1:
                            transaction_client_ref = matches[0]
                        elif len(matches) > 1:
                            transaction_client_ref = None
                            transaction_client_note = "Client name matches more than one client in Client Details."
                
                if transaction_client_ref is None and transaction_client_note is None:
                    transaction_client_note = "No matching client was found in Client Details."
                
                if transaction_client_ref is not None and folio_client_ref is not None:
                    if transaction_client_ref != folio_client_ref:
                        match_status = "CLIENT_MISMATCH"
                        reason = OrphanTransactionReason.CLIENT_MISMATCH
                        reason_detail = "Transaction client does not match folio client"
        
        # Check for missing transaction date
        if not row.get("transaction_date"):
            if match_status == "MATCHED":
                match_status = "MISSING_TRANSACTION_DATE"
            reason = OrphanTransactionReason.MISSING_TRANSACTION_DATE
            reason_detail = "Transaction has no date"
        
        # Check for missing amount
        if row.get("amount") is None or row.get("amount") == "":
            if match_status == "MATCHED":
                match_status = "MISSING_TRANSACTION_AMOUNT"
            reason = OrphanTransactionReason.MISSING_TRANSACTION_AMOUNT
            reason_detail = "Transaction has no amount"
        
        # Check for invalid transaction type
        valid_types = {"purchase", "sip", "switch_in", "switch_out", "redemption"}
        if row.get("transaction_type") not in valid_types:
            if match_status == "MATCHED":
                match_status = "INVALID_TRANSACTION_TYPE"
            reason = OrphanTransactionReason.INVALID_TRANSACTION_TYPE
            reason_detail = f"Invalid transaction type: {row.get('transaction_type')}"
        
        # Check for invalid scheme
        scheme_name = row.get("scheme_name") or row.get("source_scheme_name")
        if scheme_name:
            scheme_key = key_for_name(scheme_name)
            if scheme_key not in schemes and match_status == "MATCHED":
                match_status = "INVALID_SCHEME_REFERENCE"
                reason = OrphanTransactionReason.INVALID_SCHEME_REFERENCE
                reason_detail = f"Scheme not found: {scheme_name}"
        
        # Update row
        updated_row = row.copy()
        updated_row["match_status"] = match_status
        if reason:
            updated_row["orphan_reason"] = reason.value
            updated_row["orphan_reason_detail"] = reason_detail
        updated_rows.append(updated_row)
        
        # If orphan, create quarantine record
        if match_status != "MATCHED" and reason:
            quarantined.append(QuarantinedTransaction(
                batch_id=0,  # Will be set during confirmation
                source_row=row.get("source_row"),
                source_folio_number=row.get("source_folio_number"),
                normalized_folio_number=normalize_folio(row.get("source_folio_number") or ""),
                scheme_name=row.get("scheme_name"),
                transaction_type_raw=row.get("transaction_type_raw"),
                transaction_type=row.get("transaction_type"),
                transaction_date=row.get("transaction_date"),
                amount=parse_decimal(row.get("amount")),
                units=parse_decimal(row.get("units")),
                nav=parse_decimal(row.get("nav")),
                source_scheme_name=row.get("source_scheme_name"),
                target_scheme_name=row.get("target_scheme_name"),
                description=row.get("description"),
                source_iwell_code=row.get("iwell_code") or row.get("iwell_code_2") or row.get("app_code"),
                source_client_name=row.get("client_name"),
                matched_client_id=None,  # Could be populated if matched
                matched_folio_id=None,
                reason=reason,
                status=OrphanTransactionStatus.DETECTED,
                reason_detail=reason_detail,
            ))
    
    return updated_rows, quarantined


def _match_client(
    *,
    iwell_code: str | None,
    iwell_code_2: str | None,
    app_code: str | None,
    client_name: str,
    code_index: dict[tuple[str, str], list[int]],
    name_index: dict[str, list[int]],
) -> tuple[int | None, str | None, str | None]:
    for identifier_type, value in (
        ("iwell_code", iwell_code),
        ("iwell_code_2", iwell_code_2),
        ("app_code", app_code),
    ):
        if not value:
            continue
        matches = code_index.get((identifier_type, normalize_code(value)), [])
        if len(matches) == 1:
            return matches[0], identifier_type, None
        if len(matches) > 1:
            return (
                None,
                identifier_type,
                f"{identifier_type} matches more than one client in Client Details.",
            )

    if client_name:
        matches = name_index.get(key_for_name(client_name), [])
        if len(matches) == 1:
            return matches[0], "name", None
        if len(matches) > 1:
            return (
                None,
                "name",
                "Client name matches more than one client in Client Details.",
            )

    return None, None, "No matching client was found in Client Details."


def create_quarantine_records(
    db: Session,
    batch_id: int,
    quarantined: list[QuarantinedTransaction]
) -> list[QuarantinedTransaction]:
    """Save quarantined transactions to database."""
    for q in quarantined:
        q.batch_id = batch_id
        db.add(q)
    db.flush()
    return quarantined


def get_quarantined_transactions(
    db: Session,
    batch_id: int | None = None,
    status: str | None = None,
    reason: str | None = None,
    limit: int = 100,
    offset: int = 0,
) -> tuple[list[QuarantinedTransaction], int]:
    """Get paginated list of quarantined transactions."""
    stmt = select(QuarantinedTransaction).order_by(QuarantinedTransaction.detected_at.desc())
    
    if batch_id:
        stmt = stmt.where(QuarantinedTransaction.batch_id == batch_id)
    if status:
        stmt = stmt.where(QuarantinedTransaction.status == status)
    if reason:
        stmt = stmt.where(QuarantinedTransaction.reason == reason)
    
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    stmt = stmt.limit(limit).offset(offset)
    quarantined = db.execute(stmt).scalars().all()
    
    return list(quarantined), total


def resolve_quarantined_transaction(
    db: Session,
    quarantine_id: int,
    status: OrphanTransactionStatus,
    resolution_note: str | None = None,
    resolved_by_user_id: int | None = None,
) -> QuarantinedTransaction | None:
    """Update quarantine status and resolution."""
    quarantine = db.get(QuarantinedTransaction, quarantine_id)
    if not quarantine:
        return None
    
    quarantine.status = status
    quarantine.resolved_at = datetime.now(timezone.utc)
    quarantine.resolved_by_user_id = resolved_by_user_id
    quarantine.resolution_note = resolution_note
    quarantine.status = status
    
    if status == OrphanTransactionStatus.RESOLVED:
        quarantine.resolved_at = datetime.now(timezone.utc)
    
    db.commit()
    db.refresh(quarantine)
    return quarantine


def create_orphan_report(
    db: Session,
    batch_id: int,
    archived_at: datetime | None = None,
) -> OrphanTransactionReport:
    """Create an orphan transaction report for an import batch."""
    quarantined = db.execute(
        select(QuarantinedTransaction).where(
            QuarantinedTransaction.batch_id == batch_id
        )
    ).scalars().all()
    
    # Count by reason and status
    by_reason = {}
    by_status = {}
    orphan_details = []
    
    for q in quarantined:
        reason = q.reason.value
        by_reason[reason] = by_reason.get(reason, 0) + 1
        
        status = q.status.value
        by_status[status] = by_status.get(status, 0) + 1
        
        orphan_details.append(q.to_dict(mask_sensitive=False))
    
    report = OrphanTransactionReport(
        batch_id=batch_id,
        total_orphans=len(quarantined),
        by_reason=json.dumps(by_reason),
        by_status=json.dumps(by_status),
        orphan_details=json.dumps(orphan_details),
        archived_at=archived_at,
    )
    
    db.add(report)
    db.flush()
    return report


def check_orphan_transactions_for_confirmation(
    plan: dict[str, Any],
    transaction_rows: list[dict[str, Any]]
) -> tuple[bool, list[dict[str, Any]]]:
    """
    Check if there are orphan transactions that would block confirmation.
    
    Returns:
        (can_confirm, orphan_summaries)
    """
    orphans = []
    for row in transaction_rows:
        match_status = row.get("match_status", "matched")
        if match_status != "MATCHED":
            orphan_reason = row.get("orphan_reason")
            orphans.append({
                "source_row": row.get("source_row"),
                "source_folio_number": row.get("source_folio_number"),
                "scheme_name": row.get("scheme_name"),
                "transaction_type": row.get("transaction_type"),
                "transaction_date": row.get("transaction_date"),
                "amount": row.get("amount"),
                "match_status": match_status,
                "orphan_reason": orphan_reason,
                "orphan_reason_detail": row.get("orphan_reason_detail"),
            })
    
    can_confirm = len(orphans) == 0
    return can_confirm, orphans


def get_orphan_summary_for_batch(db: Session, batch_id: int) -> dict[str, Any]:
    """Get orphan transaction summary for a batch."""
    quarantined = db.execute(
        select(QuarantinedTransaction).where(
            QuarantinedTransaction.batch_id == batch_id
        )
    ).scalars().all()
    
    by_reason = {}
    by_status = {}
    for q in quarantined:
        reason = q.reason.value
        by_reason[reason] = by_reason.get(reason, 0) + 1
        status = q.status.value
        by_status[status] = by_status.get(status, 0) + 1
    
    return {
        "total": len(quarantined),
        "by_reason": by_reason,
        "by_status": by_status,
        "details": [q.to_dict(mask_sensitive=True) for q in quarantined],
    }


def check_can_confirm_with_orphans(
    transaction_rows: list[dict[str, Any]],
    allow_quarantine: bool = True
) -> tuple[bool, str | None, list[dict[str, Any]]]:
    """
    Check if import can be confirmed given orphan transactions.
    
    Returns:
        (can_confirm, error_message, orphans)
    """
    orphans = []
    for row in transaction_rows:
        match_status = row.get("match_status", "matched")
        if match_status != "MATCHED":
            orphan_reason = row.get("orphan_reason")
            orphans.append({
                "source_row": row.get("source_row"),
                "source_folio_number": row.get("source_folio_number"),
                "scheme_name": row.get("scheme_name"),
                "transaction_type": row.get("transaction_type"),
                "transaction_date": row.get("transaction_date"),
                "amount": row.get("amount"),
                "match_status": match_status,
                "orphan_reason": orphan_reason,
                "orphan_reason_detail": row.get("orphan_reason_detail"),
            })
    
    if not orphans:
        return True, None, []
    
    if allow_quarantine:
        # Can confirm with quarantine
        return True, None, orphans
    else:
        # Block confirmation
        error_msg = (
            f"Cannot confirm import: {len(orphans)} orphan transaction(s) detected. "
            "Either resolve the orphan transactions or enable quarantine workflow."
        )
        return False, error_msg, orphans