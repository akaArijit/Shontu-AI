"""Import archive service for preserving historical audit data during snapshot replacement."""

from __future__ import annotations

import json
import logging
from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Any

from sqlalchemy import select, func

from mfd_dashboard.db.models import (
    ImportArchive,
    ImportArchiveStatus,
    UploadBatch,
    Client,
    Folio,
    PortfolioValuation,
    Transaction,
    Scheme,
    SchemeBenchmark,
    ImportIssue,
    User,
)
from mfd_dashboard.benchmark_graph import get_benchmark_graph
from mfd_dashboard.business_review import get_business_review
from mfd_dashboard.masking import (
    mask_dashboard_response,
    mask_benchmark_graph_response,
    mask_business_review_response,
)

logger = logging.getLogger(__name__)


def create_import_archive(
    db: Any,
    original_batch: UploadBatch,
    superseded_by_batch: UploadBatch | None = None,
    archived_by_user_id: int | None = None,
) -> ImportArchive:
    """
    Create a historical audit archive of the current import snapshot.
    
    This captures the complete portfolio state, benchmark calculations,
    and audit data before a new import replaces it.
    
    Args:
        db: Database session
        original_batch: The UploadBatch being archived
        superseded_by_batch: The new batch that will supersede this one (optional)
        archived_by_user_id: ID of user who triggered the archive
        
    Returns:
        The created ImportArchive record
    """
    logger.info(f"Creating import archive for batch {original_batch.id} (import_id={original_batch.import_id})")
    
    # Gather snapshot data
    snapshot_data = _gather_snapshot_data(db, original_batch)
    
    # Generate benchmark graph snapshot
    benchmark_graph_snapshot = _generate_benchmark_graph_snapshot(db)
    
    # Generate data quality summary
    data_quality_summary = _generate_data_quality_summary(db, original_batch)
    
    # Create archive record
    archive = ImportArchive(
        original_batch_id=original_batch.id,
        import_id=original_batch.import_id,
        report_date=original_batch.report_date,
        status=ImportArchiveStatus.ACTIVE,
        archived_by_user_id=archived_by_user_id,
        superseded_by_batch_id=superseded_by_batch.id if superseded_by_batch else None,
        
        # Snapshot counts
        client_count=snapshot_data["client_count"],
        folio_count=snapshot_data["folio_count"],
        portfolio_count=snapshot_data["portfolio_count"],
        transaction_count=snapshot_data["transaction_count"],
        scheme_count=snapshot_data["scheme_count"],
        issue_count=snapshot_data["issue_count"],
        
        # Checksums
        client_hash=original_batch.client_hash,
        folios_hash=original_batch.folios_hash,
        portfolio_hash=original_batch.portfolio_hash,
        transaction_hash=original_batch.transaction_hash,
        
        # Financial data
        total_folio_aum=original_batch.total_folio_aum,
        total_client_current_value=original_batch.total_client_current_value,
        portfolio_total_current_value=original_batch.portfolio_total_current_value,
        
        # Snapshots
        benchmark_graph_snapshot=benchmark_graph_snapshot,
        data_quality_summary=data_quality_summary,
        
        notes=f"Archived prior to import {superseded_by_batch.import_id if superseded_by_batch else 'unknown'}",
    )
    
    db.add(archive)
    db.flush()
    
    logger.info(f"Created import archive {archive.id} for batch {original_batch.id}")
    return archive


def _gather_snapshot_data(db: Any, batch: UploadBatch) -> dict[str, int]:
    """Gather counts of all entities in the current snapshot."""
    # Client is a master table - count distinct clients that have folios in this batch
    client_count = db.scalar(
        select(func.count(func.distinct(Client.id)))
        .select_from(Client)
        .join(Folio, Folio.client_id == Client.id)
        .where(Folio.batch_id == batch.id)
    ) or 0
    
    return {
        "client_count": client_count,
        "folio_count": db.scalar(select(func.count(Folio.id)).where(Folio.batch_id == batch.id)) or 0,
        "portfolio_count": db.scalar(select(func.count(PortfolioValuation.id)).where(PortfolioValuation.batch_id == batch.id)) or 0,
        "transaction_count": db.scalar(select(func.count(Transaction.id)).where(Transaction.batch_id == batch.id)) or 0,
        "scheme_count": db.scalar(select(func.count(Scheme.id)).where(Scheme.id.in_(
            select(Folio.scheme_id).where(Folio.batch_id == batch.id)
        ))) or 0,
        "issue_count": db.scalar(select(func.count(ImportIssue.id)).where(ImportIssue.batch_id == batch.id)) or 0,
    }


def _generate_benchmark_graph_snapshot(db: Any) -> str | None:
    """Generate a JSON snapshot of the current benchmark graph."""
    try:
        # Get the benchmark graph (this includes all calculations)
        graph = get_benchmark_graph(db)
        # Mask sensitive data in the graph
        masked = mask_benchmark_graph_response(graph)
        return json.dumps(masked, ensure_ascii=False)
    except Exception as e:
        logger.warning(f"Failed to generate benchmark graph snapshot: {e}")
        return None


def _generate_data_quality_summary(db: Any, batch: UploadBatch) -> str | None:
    """Generate a JSON summary of data quality issues."""
    try:
        review = get_business_review(db)
        masked = mask_business_review_response(review)
        return json.dumps(masked, ensure_ascii=False)
    except Exception as e:
        logger.warning(f"Failed to generate data quality summary: {e}")
        return None


def mark_archive_superseded(
    db: Any,
    archive_id: int,
    superseded_by_batch_id: int,
) -> ImportArchive | None:
    """Mark an archive as superseded by a newer import."""
    archive = db.get(ImportArchive, archive_id)
    if not archive:
        return None
    
    if archive.status == ImportArchiveStatus.ACTIVE:
        archive.status = ImportArchiveStatus.ARCHIVED
        archive.superseded_by_batch_id = superseded_by_batch_id
        db.commit()
        logger.info(f"Archive {archive_id} marked as superseded by batch {superseded_by_batch_id}")
    return archive


def get_import_archives(
    db: Any,
    status: ImportArchiveStatus | None = None,
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[ImportArchive], int]:
    """Get paginated list of import archives."""
    stmt = select(ImportArchive).order_by(ImportArchive.created_at.desc())
    
    if status:
        stmt = stmt.where(ImportArchive.status == status)
    
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    stmt = stmt.limit(limit).offset(offset)
    archives = db.execute(stmt).scalars().all()
    
    return list(archives), total


def get_import_archive_detail(
    db: Any,
    archive_id: int,
    include_details: bool = False,
) -> ImportArchive | None:
    """Get detailed import archive by ID."""
    archive = db.get(ImportArchive, archive_id)
    return archive


def get_latest_active_archive(db: Any) -> ImportArchive | None:
    """Get the most recent active archive."""
    stmt = (
        select(ImportArchive)
        .where(ImportArchive.status == ImportArchiveStatus.ACTIVE)
        .order_by(ImportArchive.created_at.desc())
        .limit(1)
    )
    return db.execute(stmt).scalar_one_or_none()