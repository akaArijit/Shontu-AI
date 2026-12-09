"""Local API routes for the four-file InvestWell snapshot."""

from __future__ import annotations

import hashlib
import logging
import secrets
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

logger = logging.getLogger(__name__)

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    Query,
    Request,
    Response,
    UploadFile,
)
from pydantic import BaseModel
from sqlalchemy import text, func, select
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from mfd_dashboard.auth import require_admin, require_viewer
from mfd_dashboard.rate_limiter import apply_rate_limit, normalize_endpoint
from mfd_dashboard.validation import (
    ValidationError,
    format_validation_error,
    validate_pagination,
    validate_date,
    validate_file_type,
    validate_file_size,
    validate_uuid,
)
from mfd_dashboard.benchmark_coverage import build_benchmark_coverage
from mfd_dashboard.benchmark_data import (
    benchmark_level_names,
    benchmark_level_summaries,
    import_benchmark_levels,
)
from mfd_dashboard.tri_job_processor import create_tri_fetch_job
from mfd_dashboard.db.models import TriFetchJob, TriFetchJobStatus, ImportArchive, ImportArchiveStatus
from mfd_dashboard.import_archive import (
    get_import_archives,
    get_import_archive_detail,
    get_latest_active_archive,
)
from mfd_dashboard.benchmark_graph import get_benchmark_graph
from mfd_dashboard.client_benchmark import get_client_benchmark_comparison
from mfd_dashboard.benchmark_mappings import (
    DEFAULT_BENCHMARK,
    accept_benchmark_suggestions,
    accept_high_confidence_suggestions,
    apply_mapping_import,
    bulk_update_benchmark_mappings,
    export_benchmark_mappings,
    keyword_mapping_rule,
    list_benchmark_mappings,
    preview_mapping_import,
    update_benchmark_mapping,
)
from mfd_dashboard.benchmarks import benchmark_names
from mfd_dashboard.business_review import get_business_review
from mfd_dashboard.core.config import get_config
from mfd_dashboard.core.paths import UPLOADS_DIR
from mfd_dashboard.core.settings import API_PREFIX
from mfd_dashboard.dashboard import get_dashboard
from mfd_dashboard.db.session import get_db
from mfd_dashboard.demo import DemoDataExistsError, load_demo_data
from mfd_dashboard.ingest.service import confirm_import, preview_import
from mfd_dashboard.ingest.xlsx import WorkbookError
from mfd_dashboard.masking import (
    mask_dashboard_response,
    mask_business_review_response,
    mask_benchmark_graph_response,
    mask_import_preview,
    reset_pseudonym_map,
)


router = APIRouter(prefix=API_PREFIX)

MAX_FILE_SIZE = 25 * 1024 * 1024
UPLOAD_CHUNK_SIZE = 1024 * 1024


class BenchmarkMappingUpdate(BaseModel):
    benchmark_name: str


class BenchmarkBulkMappingUpdate(BaseModel):
    scheme_ids: list[int]
    benchmark_name: str


class BenchmarkSuggestionAccept(BaseModel):
    scheme_ids: list[int] | None = None


class BenchmarkKeywordMapping(BaseModel):
    keyword: str
    benchmark_name: str
    apply: bool = False


def _validate_filename(file: UploadFile, label: str) -> tuple[str, str]:
    name = Path(file.filename or "").name
    suffix = Path(name).suffix.lower()
    if suffix not in {".xlsx", ".csv"}:
        raise HTTPException(
            status_code=400,
            detail=f"{label} must be an .xlsx or .csv file.",
        )
    if not name:
        raise HTTPException(status_code=400, detail=f"{label} has no file name.")
    return name, suffix


async def _store_upload(
    file: UploadFile,
    label: str,
    target: Path,
) -> tuple[str, int, str]:
    """Write one upload to a temporary file while hashing it.

    Keeping the original bytes out of process memory is what lets the preview
    read large exports in a streaming pass.  The file is deleted when the
    request finishes.
    """

    name, _ = _validate_filename(file, label)
    digest = hashlib.sha256()
    size = 0
    try:
        with target.open("wb") as output:
            while True:
                chunk = await file.read(UPLOAD_CHUNK_SIZE)
                if not chunk:
                    break
                size += len(chunk)
                if size > MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail=(
                            f"{label} is larger than 25 MB. Please export a "
                            "smaller file or split the snapshot."
                        ),
                    )
                digest.update(chunk)
                output.write(chunk)
    except Exception:
        target.unlink(missing_ok=True)
        raise
    if size == 0:
        target.unlink(missing_ok=True)
        raise HTTPException(status_code=400, detail=f"{label} is empty.")
    return name, size, digest.hexdigest()


async def _read_mapping_upload(file: UploadFile) -> bytes:
    """Read a small mapping file into memory with the same upload limit."""

    name, _ = _validate_filename(file, "Mapping file")
    chunks: list[bytes] = []
    size = 0
    while True:
        chunk = await file.read(UPLOAD_CHUNK_SIZE)
        if not chunk:
            break
        size += len(chunk)
        if size > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail=(
                    f"{name} is larger than 25 MB. Export a smaller mapping "
                    "file."
                ),
            )
        chunks.append(chunk)
    if size == 0:
        raise HTTPException(status_code=400, detail=f"{name} is empty.")
    return b"".join(chunks)


def _temporary_upload_dir() -> tempfile.TemporaryDirectory[str]:
    UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    return tempfile.TemporaryDirectory(
        prefix="mfd-upload-",
        dir=str(UPLOADS_DIR),
    )


@router.get("/health")
def health() -> dict:
    return {"status": "healthy", "service": "mfd-dashboard-api", "version": "0.6.0"}


@router.get("/dashboard")
def dashboard(
    db: Session = Depends(get_db),
    current_user = Depends(require_viewer),
) -> dict:
    reset_pseudonym_map()
    return mask_dashboard_response(get_dashboard(db))


@router.get("/business-review")
def business_review(
    performance: Literal[
        "all",
        "ahead",
        "behind",
        "in_line",
        "not_available",
        "needs_review",
    ] = Query("all"),
    benchmark: str = Query("all"),
    client: str = Query("all"),
    min_current_value: float | None = Query(None, ge=0),
    sort: Literal[
        "current_value",
        "difference",
        "xirr",
        "client_name",
    ] = Query("current_value"),
    direction: Literal["asc", "desc"] = Query("desc"),
    db: Session = Depends(get_db),
    current_user = Depends(require_viewer),
) -> dict:
    reset_pseudonym_map()
    return mask_business_review_response(
        get_business_review(
            db,
            performance=performance,
            benchmark=benchmark,
            client=client,
            min_current_value=min_current_value,
            sort=sort,
            direction=direction,
        )
    )


@router.get("/benchmark-graph")
def benchmark_graph(
    db: Session = Depends(get_db),
    current_user = Depends(require_viewer),
) -> dict:
    reset_pseudonym_map()
    return mask_benchmark_graph_response(get_benchmark_graph(db))


@router.get("/client-benchmark")
def client_benchmark(
    db: Session = Depends(get_db),
    current_user = Depends(require_viewer),
) -> dict:
    return get_client_benchmark_comparison(db)


@router.get("/benchmarks")
def benchmarks(
    current_user = Depends(require_viewer),
) -> dict:
    return {
        "benchmarks": benchmark_names(),
        "note": (
            "Suggested benchmark categories. Automatic mappings remain Needs "
            "Review until saved on the local mapping screen."
        ),
    }


@router.get("/benchmark-mappings")
def benchmark_mappings(
    db: Session = Depends(get_db),
    current_user = Depends(require_viewer),
) -> dict:
    return list_benchmark_mappings(db)


@router.get("/benchmarks/coverage")
def benchmark_coverage(
    db: Session = Depends(get_db),
    current_user = Depends(require_viewer),
) -> dict:
    return build_benchmark_coverage(db)


@router.patch("/benchmark-mappings/{scheme_id}")
def benchmark_mapping_update(
    scheme_id: int,
    payload: BenchmarkMappingUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    try:
        return update_benchmark_mapping(db, scheme_id, payload.benchmark_name)
    except LookupError as exc:
        db.rollback()
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception:
        db.rollback()
        raise


@router.post("/benchmark-mappings/bulk")
def benchmark_mapping_bulk(
    payload: BenchmarkBulkMappingUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    try:
        return bulk_update_benchmark_mappings(
            db,
            payload.scheme_ids,
            payload.benchmark_name,
        )
    except ValueError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception:
        db.rollback()
        raise


@router.post("/benchmark-mappings/accept-suggestions")
def benchmark_mapping_accept_suggestions(
    payload: BenchmarkSuggestionAccept | None = None,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    try:
        return accept_benchmark_suggestions(
            db,
            payload.scheme_ids if payload is not None else None,
        )
    except ValueError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception:
        db.rollback()
        raise


@router.post("/benchmark-mappings/accept-high-confidence")
def benchmark_mapping_accept_high_confidence(
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    try:
        return accept_high_confidence_suggestions(db)
    except ValueError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception:
        db.rollback()
        raise


@router.post("/benchmark-mappings/keyword")
def benchmark_mapping_keyword(
    payload: BenchmarkKeywordMapping,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    try:
        return keyword_mapping_rule(
            db,
            payload.keyword,
            payload.benchmark_name,
            apply=payload.apply,
        )
    except ValueError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception:
        db.rollback()
        raise


@router.post("/data/reset")
def reset_data(
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    """Delete the current snapshot and scheme catalog, then re‑seed the default Indian fund list."""
    # Remove snapshot tables first (FK order)
    db.execute(text("DELETE FROM transactions"))
    db.execute(text("DELETE FROM folios"))
    db.execute(text("DELETE FROM clients"))
    db.execute(text("DELETE FROM portfolio_valuations"))
    db.execute(text("DELETE FROM import_issues"))
    db.execute(text("DELETE FROM upload_batches"))
    # Remove scheme‑level data
    db.execute(text("DELETE FROM scheme_benchmarks"))
    db.execute(text("DELETE FROM benchmark_levels"))
    db.execute(text("DELETE FROM schemes"))
    db.commit()

    # Re‑seed default Indian‑style fund names
    from mfd_dashboard.ingest.values import key_for_name
    from mfd_dashboard.db.models import Scheme

    default_funds = [
        "Apex Bluechip Fund",
        "Apex Flexi Cap Fund",
        "Apex Midcap Opportunities Fund",
        "Apex Small Cap 250 Fund",
        "Apex ELSS Tax Saver Fund",
        "Apex Hybrid Balanced Fund",
        "Apex Liquid Fund",
        "Apex Overnight Fund",
        "Apex Multi Asset Fund",
        "Apex PSU Equity Fund",
        "Apex Index Nifty 50 Fund",
    ]
    for name in default_funds:
        nk = key_for_name(name)
        db.add(Scheme(name=name, name_key=nk, normalized_name=nk))
    db.commit()

    return {"status": "ok", "message": "All data cleared and default fund catalog restored."}


@router.get("/benchmark-mappings/export")
def benchmark_mapping_export(
    format: Literal["csv", "xlsx"] = Query("csv"),
    db: Session = Depends(get_db),
    current_user = Depends(require_viewer),
) -> Response:
    try:
        content, media_type, filename = export_benchmark_mappings(db, format)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return Response(
        content=content,
        media_type=media_type,
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Cache-Control": "no-store",
        },
    )


@router.post("/benchmark-mappings/import/preview")
async def benchmark_mapping_import_preview(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    content = await _read_mapping_upload(file)
    try:
        return preview_mapping_import(db, file.filename or "", content)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/benchmark-mappings/import/apply")
async def benchmark_mapping_import_apply(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    content = await _read_mapping_upload(file)
    try:
        return apply_mapping_import(db, file.filename or "", content)
    except ValueError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception:
        db.rollback()
        raise


@router.get("/benchmarks/levels")
def benchmark_levels(
    db: Session = Depends(get_db),
    current_user = Depends(require_viewer),
) -> dict:
    summaries = benchmark_level_summaries(db)
    return {
        "summaries": summaries,
        "benchmark_names": benchmark_level_names(db),
        "total_benchmarks": len(summaries),
        "total_levels": sum(item["level_count"] for item in summaries),
    }


@router.post("/benchmarks/levels/refresh")
async def benchmark_levels_refresh(
    request: Request,
    years: int = Query(5, ge=1, le=20),
    benchmark_names: list[str] | None = Query(None),
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    """
    Enqueue TRI data fetch jobs for benchmarks.

    If benchmark_names is provided, only enqueue jobs for those benchmarks.
    Otherwise, enqueue jobs for all benchmarks that have at least one reviewed mapping.
    Returns immediately with job IDs - use /benchmarks/levels/refresh/{job_id} to check status.
    """
    # Apply rate limiting
    rate_limit_headers = apply_rate_limit(request, "/benchmarks/levels/refresh")
    
    # Validate years parameter
    if years < 1 or years > 20:
        raise HTTPException(status_code=422, detail="years must be between 1 and 20")
    
    # Validate benchmark_names if provided
    if benchmark_names is not None:
        if len(benchmark_names) > 50:
            raise HTTPException(status_code=422, detail="Too many benchmark names (max 50)")
        for name in benchmark_names:
            if not name or len(name) > 200:
                raise HTTPException(status_code=422, detail="Invalid benchmark name")
        benchmarks = [name for name in benchmark_names if name != DEFAULT_BENCHMARK]
    else:
        # Get benchmarks that have at least one reviewed mapping
        from mfd_dashboard.benchmark_mappings import DEFAULT_BENCHMARK
        from mfd_dashboard.db.models import SchemeBenchmark, Scheme
        mapped_benchmarks = db.scalars(
            select(SchemeBenchmark.benchmark_name)
            .join(Scheme, Scheme.id == SchemeBenchmark.scheme_id)
            .where(
                SchemeBenchmark.benchmark_name != DEFAULT_BENCHMARK,
                SchemeBenchmark.status == "reviewed",
            )
            .distinct()
        ).all()
        benchmarks = list(mapped_benchmarks)

    if not benchmarks:
        return {
            "enqueued": 0,
            "jobs": [],
            "message": "No benchmarks with reviewed mappings to fetch",
            "succeeded": 0,
            "failed": 0,
            "attempted": 0,
            "date_range": {"from": "", "to": ""},
            "stats": {"created": 0, "updated": 0, "skipped": 0},
            "unsupported": [],
            "benchmarks": [],
            "errors": [],
        }

    jobs = []
    errors = []
    for bench_name in benchmarks:
        try:
            job = create_tri_fetch_job(
                db,
                bench_name,
                years=years,
                requested_by_user_id=current_user.id,
            )
            jobs.append(job.to_dict(mask_sensitive=False))
        except ValueError as e:
            errors.append({"benchmark": bench_name, "error": str(e)})

    response = {
        "enqueued": len(jobs),
        "jobs": jobs,
        "errors": errors,
        "message": f"Enqueued {len(jobs)} TRI fetch job(s)",
    }
    
    # Add rate limit headers
    for key, value in rate_limit_headers.items():
        response[key] = value
    return response


@router.get("/benchmarks/levels/refresh/{job_id}")
async def benchmark_levels_refresh_status(
    request: Request,
    job_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_viewer),
) -> dict:
    """
    Get the status of a TRI fetch job.
    
    Returns job details including status, progress, and results.
    """
    # Apply rate limiting (lighter for status checks)
    rate_limit_headers = apply_rate_limit(request, "/benchmarks/levels/refresh/{job_id}")
    
    job = db.get(TriFetchJob, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    response = job.to_dict(mask_sensitive=False)
    
    # Add rate limit headers
    for key, value in rate_limit_headers.items():
        response[key] = value
    return response


@router.get("/benchmarks/levels/refresh")
async def benchmark_levels_refresh_list(
    request: Request,
    status: str | None = Query(None),
    benchmark_name: str | None = Query(None),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user = Depends(require_viewer),
) -> dict:
    """
    List TRI fetch jobs with optional filtering.
    """
    # Apply rate limiting
    rate_limit_headers = apply_rate_limit(request, "/benchmarks/levels/refresh")
    
    # Validate pagination
    limit, offset = validate_pagination(limit, offset)
    
    stmt = select(TriFetchJob).order_by(TriFetchJob.created_at.desc())
    
    if status:
        try:
            status_enum = TriFetchJobStatus(status.lower())
            stmt = stmt.where(TriFetchJob.status == status_enum)
        except ValueError:
            raise HTTPException(status_code=422, detail=f"Invalid status: {status}")
    
    if benchmark_name:
        if len(benchmark_name) > 200:
            raise HTTPException(status_code=422, detail="benchmark_name too long")
        stmt = stmt.where(TriFetchJob.benchmark_name.ilike(f"%{benchmark_name}%"))
    
    total = db.execute(select(func.count()).select_from(stmt.subquery())).scalar()
    stmt = stmt.limit(limit).offset(offset)
    jobs = db.execute(stmt).scalars().all()
    
    response = {
        "total": total,
        "jobs": [job.to_dict(mask_sensitive=False) for job in jobs],
    }
    
    # Add rate limit headers
    for key, value in rate_limit_headers.items():
        response[key] = value
    return response


@router.post("/benchmarks/levels/refresh/{job_id}/retry")
async def benchmark_levels_refresh_retry(
    request: Request,
    job_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    """
    Retry a failed TRI fetch job.
    
    Only jobs with status FAILED or CANCELLED can be retried.
    Resets attempt count and re-queues the job.
    Admin only.
    """
    # Apply rate limiting
    rate_limit_headers = apply_rate_limit(request, "/benchmarks/levels/refresh/{job_id}/retry")
    
    job = db.get(TriFetchJob, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    if job.status not in (TriFetchJobStatus.FAILED, TriFetchJobStatus.CANCELLED):
        raise HTTPException(
            status_code=400,
            detail=f"Cannot retry job with status '{job.status.value}'. Only FAILED or CANCELLED jobs can be retried."
        )
    
    # Check for existing pending/running job for same benchmark
    existing = db.execute(
        select(TriFetchJob).where(
            TriFetchJob.benchmark_name == job.benchmark_name,
            TriFetchJob.id != job.id,
            TriFetchJob.status.in_([
                TriFetchJobStatus.QUEUED,
                TriFetchJobStatus.RUNNING,
                TriFetchJobStatus.RECOVERING,
            ]),
        )
    ).scalar_one_or_none()
    
    if existing:
        raise HTTPException(
            status_code=409,
            detail=f"Another job for '{job.benchmark_name}' is already {existing.status.value} (job ID: {existing.id})"
        )
    
    # Reset job for retry
    job.status = TriFetchJobStatus.QUEUED
    job.attempt = 0
    job.error_message = None
    job.lock_token = None
    job.lock_expires_at = None
    job.lock_owner_id = None
    job.lock_acquired_at = None
    job.last_heartbeat_at = None
    job.started_at = None
    job.completed_at = None
    job.records_processed = 0
    job.records_created = 0
    job.records_updated = 0
    job.recovery_count = 0
    job.last_recovery_at = None
    
    db.commit()
    db.refresh(job)
    
    logger.info("Admin %s retried TRI fetch job %d", current_user.username, job_id)
    response = job.to_dict(mask_sensitive=False)
    
    # Add rate limit headers
    for key, value in rate_limit_headers.items():
        response[key] = value
    return response


@router.post("/benchmarks/levels/refresh/{job_id}/cancel")
async def benchmark_levels_refresh_cancel(
    request: Request,
    job_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    """
    Cancel a queued TRI fetch job.
    
    Only jobs with status QUEUED can be cancelled.
    Admin only.
    """
    # Apply rate limiting
    rate_limit_headers = apply_rate_limit(request, "/benchmarks/levels/refresh/{job_id}/cancel")
    
    job = db.get(TriFetchJob, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    if job.status != TriFetchJobStatus.QUEUED:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot cancel job with status '{job.status.value}'. Only QUEUED jobs can be cancelled."
        )
    
    job.status = TriFetchJobStatus.CANCELLED
    job.completed_at = datetime.now(timezone.utc)
    job.error_message = f"Cancelled by admin {current_user.username}"
    job.lock_token = None
    job.lock_expires_at = None
    job.lock_owner_id = None
    
    db.commit()
    db.refresh(job)
    
    logger.info("Admin %s cancelled TRI fetch job %d", current_user.username, job_id)
    response = job.to_dict(mask_sensitive=False)
    
    # Add rate limit headers
    for key, value in rate_limit_headers.items():
        response[key] = value
    return response


@router.post("/benchmarks/levels/refresh/recover-stale")
async def benchmark_levels_refresh_recover_stale(
    request: Request,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    """
    Manually trigger recovery of stale TRI fetch jobs.
    
    Identifies RUNNING jobs with expired locks, timed out jobs,
    or jobs owned by dead workers and recovers them.
    Admin only.
    """
    # Apply rate limiting
    rate_limit_headers = apply_rate_limit(request, "/benchmarks/levels/refresh/recover-stale")
    
    from mfd_dashboard.tri_job_processor import recover_stale_jobs
    
    worker_id = f"admin-recovery-{secrets.token_hex(8)}"
    recovered_count = recover_stale_jobs(db, worker_id)
    
    logger.info("Admin %s triggered stale job recovery, recovered %d jobs", 
                current_user.username, recovered_count)
    
    response = {
        "recovered_jobs": recovered_count,
        "message": f"Recovered {recovered_count} stale job(s)"
    }
    
    # Add rate limit headers
    for key, value in rate_limit_headers.items():
        response[key] = value
    return response


@router.get("/import-archives")
async def import_archives_list(
    status: str | None = Query(None),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    """
    List import archives with optional filtering.
    Admin only.
    """
    stmt = select(ImportArchive).order_by(ImportArchive.created_at.desc())
    
    if status:
        try:
            status_enum = ImportArchiveStatus(status.lower())
            stmt = stmt.where(ImportArchive.status == status_enum)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid status: {status}")
    
    total = db.execute(select(func.count()).select_from(stmt.subquery())).scalar()
    stmt = stmt.limit(limit).offset(offset)
    archives = db.execute(stmt).scalars().all()
    
    return {
        "total": total,
        "archives": [archive.to_dict(mask_sensitive=True) for archive in archives],
    }


@router.get("/import-archives/latest")
async def import_archive_latest(
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    """
    Get the most recent active import archive.
    Admin only.
    """
    archive = get_latest_active_archive(db)
    if not archive:
        raise HTTPException(status_code=404, detail="No active archive found")
    return archive.to_dict(mask_sensitive=True, include_details=True)


# Quarantined Transaction endpoints
@router.get("/quarantined-transactions")
async def quarantined_transactions_list(
    batch_id: int | None = Query(None),
    status: str | None = Query(None),
    reason: str | None = Query(None),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    """
    List quarantined (orphan) transactions with optional filters.
    Admin only.
    """
    from mfd_dashboard.orphan_transactions import get_quarantined_transactions
    from mfd_dashboard.db.models import OrphanTransactionStatus, OrphanTransactionReason
    
    try:
        status_enum = OrphanTransactionStatus(status) if status else None
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid status: {status}")
    
    try:
        reason_enum = OrphanTransactionReason(reason) if reason else None
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid reason: {reason}")
    
    quarantined, total = get_quarantined_transactions(
        db, batch_id=batch_id, status=status, reason=reason, limit=limit, offset=offset
    )
    
    return {
        "total": total,
        "quarantined_transactions": [q.to_dict(mask_sensitive=True) for q in quarantined],
    }


@router.get("/quarantined-transactions/{quarantine_id}")
async def quarantined_transaction_detail(
    quarantine_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    """
    Get detailed information about a quarantined transaction.
    Admin only.
    """
    from mfd_dashboard.db.models import QuarantinedTransaction
    quarantine = db.get(QuarantinedTransaction, quarantine_id)
    if not quarantine:
        raise HTTPException(status_code=404, detail="Quarantined transaction not found")
    return quarantine.to_dict(mask_sensitive=False)


@router.post("/quarantined-transactions/{quarantine_id}/resolve")
async def resolve_quarantined_transaction(
    quarantine_id: int,
    status: str,
    resolution_note: str | None = None,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    """
    Resolve or release a quarantined transaction.
    Admin only.
    """
    from mfd_dashboard.orphan_transactions import resolve_quarantined_transaction
    from mfd_dashboard.db.models import OrphanTransactionStatus
    
    try:
        status_enum = OrphanTransactionStatus(status)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid status: {status}")
    
    if status_enum not in (OrphanTransactionStatus.RESOLVED, OrphanTransactionStatus.RELEASED, OrphanTransactionStatus.ARCHIVED):
        raise HTTPException(status_code=400, detail="Invalid resolution status")
    
    quarantine = resolve_quarantined_transaction(
        db, quarantine_id, status_enum, resolution_note=resolution_note,
        resolved_by_user_id=current_user.id if hasattr(current_user, 'id') else None
    )
    
    if not quarantine:
        raise HTTPException(status_code=404, detail="Quarantined transaction not found")
    
    return quarantine.to_dict(mask_sensitive=False)


@router.get("/quarantined-transactions/summary/{batch_id}")
async def quarantined_transactions_summary(
    batch_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    """
    Get orphan transaction summary for a batch.
    Admin only.
    """
    from mfd_dashboard.orphan_transactions import get_orphan_summary_for_batch
    summary = get_orphan_summary_for_batch(db, batch_id)
    return summary


# Duplicate Transaction endpoints
@router.get("/duplicate-transactions")
async def duplicate_transactions_list(
    batch_id: int | None = Query(None),
    status: str | None = Query(None),
    reason: str | None = Query(None),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    """
    List duplicate transaction records with optional filters.
    Admin only.
    """
    from mfd_dashboard.db.models import (
        DuplicateTransactionRecord, 
        DuplicateTransactionStatus, 
        DuplicateTransactionReason
    )
    
    try:
        status_enum = DuplicateTransactionStatus(status) if status else None
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid status: {status}")
    
    try:
        reason_enum = DuplicateTransactionReason(reason) if reason else None
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid reason: {reason}")
    
    stmt = select(DuplicateTransactionRecord)
    
    if batch_id is not None:
        stmt = stmt.where(DuplicateTransactionRecord.batch_id == batch_id)
    if status:
        stmt = stmt.where(DuplicateTransactionRecord.status == status)
    if reason:
        stmt = stmt.where(DuplicateTransactionRecord.reason == DuplicateTransactionReason(reason))
    
    total = db.execute(select(func.count()).select_from(stmt.subquery())).scalar()
    stmt = stmt.order_by(DuplicateTransactionRecord.detected_at.desc()).limit(limit).offset(offset)
    records = db.execute(stmt).scalars().all()
    
    return {
        "total": total,
        "duplicate_transactions": [r.to_dict(mask_sensitive=True) for r in records],
    }


@router.get("/duplicate-transactions/{record_id}")
async def duplicate_transaction_detail(
    record_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    """
    Get detailed information about a duplicate transaction record.
    Admin only.
    """
    from mfd_dashboard.db.models import DuplicateTransactionRecord
    record = db.get(DuplicateTransactionRecord, record_id)
    if not record:
        raise HTTPException(status_code=404, detail="Duplicate transaction record not found")
    return record.to_dict(mask_sensitive=False)


@router.get("/duplicate-transactions/groups/{group_id}")
async def duplicate_transaction_group_detail(
    group_id: str,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    """
    Get all records in a duplicate transaction group.
    Admin only.
    """
    from mfd_dashboard.db.models import DuplicateTransactionRecord, DuplicateTransactionGroup
    group = db.scalar(
        select(DuplicateTransactionGroup).where(DuplicateTransactionGroup.group_id == group_id)
    )
    if not group:
        raise HTTPException(status_code=404, detail="Duplicate transaction group not found")
    
    stmt = select(DuplicateTransactionRecord).where(
        DuplicateTransactionRecord.group_id == group_id
    ).order_by(DuplicateTransactionRecord.ordinal_in_group)
    records = db.execute(stmt).scalars().all()
    
    return {
        "group": group.to_dict(mask_sensitive=True) if hasattr(group, 'to_dict') else {
            "group_id": group.group_id,
            "batch_id": group.batch_id,
            "identity_key": group.identity_key,
            "size": group.size,
            "status": group.status,
            "created_at": group.created_at.isoformat() if group.created_at else None,
            "resolved_at": group.resolved_at.isoformat() if group.resolved_at else None,
        },
        "records": [r.to_dict(mask_sensitive=False) for r in records],
    }


@router.post("/duplicate-transactions/groups/{group_id}/resolve")
async def resolve_duplicate_group(
    group_id: str,
    action: str,
    resolution_note: str | None = None,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    """
    Resolve a duplicate transaction group.
    Admin only.
    Actions: keep_first, release_all, archive
    """
    from mfd_dashboard.duplicate_transactions import resolve_duplicate_group
    
    if action not in ("keep_first", "release_all", "archive"):
        raise HTTPException(status_code=400, detail="Invalid action. Must be: keep_first, release_all, or archive")
    
    success = resolve_duplicate_group(
        db, group_id, action, 
        current_user.id if hasattr(current_user, 'id') else None,
        resolution_note
    )
    
    if not success:
        raise HTTPException(status_code=404, detail="Duplicate group not found or invalid action")
    
    return {"success": True, "group_id": group_id, "action": action}


@router.get("/duplicate-transactions/summary/{batch_id}")
async def duplicate_transactions_summary(
    batch_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    """
    Get duplicate transaction summary for a batch.
    Admin only.
    """
    from mfd_dashboard.duplicate_transactions import get_duplicate_summary_for_batch
    summary = get_duplicate_summary_for_batch(db, batch_id)
    return summary


@router.get("/import-archives/{archive_id}")
async def import_archive_detail(
    archive_id: int,
    include_details: bool = Query(False),
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    """
    Get detailed import archive by ID.
    Admin only.
    """
    archive = get_import_archive_detail(db, archive_id, include_details=include_details)
    if not archive:
        raise HTTPException(status_code=404, detail="Archive not found")
    return archive.to_dict(mask_sensitive=True, include_details=include_details)


@router.get("/import-archives/latest")
async def import_archive_latest(
    include_details: bool = Query(True),
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    """
    Get latest active import archive.
    Admin only.
    """
    archive = get_latest_active_archive(db)
    if not archive:
        raise HTTPException(status_code=404, detail="No active archive found")
    return archive.to_dict(mask_sensitive=True, include_details=include_details)


@router.post("/benchmarks/levels/import")
async def benchmark_levels_import(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    try:
        with _temporary_upload_dir() as temp_dir:
            name, _ = _validate_filename(file, "Benchmark level file")
            suffix = Path(name).suffix.lower()
            target = Path(temp_dir) / f"benchmark-levels{suffix}"
            original_name, _, _ = await _store_upload(
                file,
                "Benchmark level file",
                target,
            )
            return await run_in_threadpool(
                import_benchmark_levels,
                db,
                target,
                original_name,
            )
    except WorkbookError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except ValueError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise


@router.post("/imports/preview")
async def import_preview(
    request: Request,
    clients_file: UploadFile = File(...),
    folios_file: UploadFile = File(...),
    portfolio_file: UploadFile = File(...),
    transactions_file: UploadFile | None = File(None),
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    # Apply rate limiting
    rate_limit_headers = apply_rate_limit(request, "/imports/preview")
    
    try:
        # Validate file types and sizes
        for kind, label, file in (
            ("clients", "Client Details file", clients_file),
            ("folios", "Folios file", folios_file),
            ("portfolio", "Portfolio Valuation file", portfolio_file),
        ):
            validate_file_type(file, [".xlsx", ".csv"], label)
            validate_file_size(file, max_size_mb=25, field_name=label)
        
        if transactions_file is not None:
            validate_file_type(transactions_file, [".xlsx", ".csv"], "Transaction Statement file")
            validate_file_size(transactions_file, max_size_mb=25, field_name="Transaction Statement file")
        
        with _temporary_upload_dir() as temp_dir:
            root = Path(temp_dir)
            uploads: list[dict] = []
            for kind, label, file in (
                ("clients", "Client Details file", clients_file),
                ("folios", "Folios file", folios_file),
                ("portfolio", "Portfolio Valuation file", portfolio_file),
            ):
                name, _ = _validate_filename(file, label)
                target = root / f"{kind}{Path(name).suffix.lower()}"
                original_name, _, _ = await _store_upload(file, label, target)
                uploads.append(
                    {"kind": kind, "name": original_name, "path": target}
                )
            if transactions_file is not None:
                label = "Transaction Statement file"
                name, _ = _validate_filename(transactions_file, label)
                target = root / f"transactions{Path(name).suffix.lower()}"
                original_name, _, _ = await _store_upload(
                    transactions_file,
                    label,
                    target,
                )
                uploads.append(
                    {
                        "kind": "transactions",
                        "name": original_name,
                        "path": target,
                    }
                )

            files = {
                item["kind"]: (item["name"], item["path"])
                for item in uploads
            }
            preview = preview_import(files, db)
            response = mask_import_preview(preview)
            # Add rate limit headers to response
            for key, value in rate_limit_headers.items():
                response[key] = value
            return response
    except ValidationError as exc:
        raise HTTPException(status_code=422, detail=format_validation_error(exc.errors)) from exc
    except WorkbookError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except ValueError as exc:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except HTTPException:
        raise
    except OSError as exc:
        raise HTTPException(
            status_code=500,
            detail=(
                "The uploaded files could not be read from local temporary "
                "storage. Check that the data folder is writable and try again."
            ),
        ) from exc


@router.post("/imports/{import_id}/confirm")
def import_confirm(
    request: Request,
    import_id: str,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    # Check if import is locked via configuration
    config = get_config()
    if config.import_locked:
        raise HTTPException(
            status_code=403,
            detail="Import confirmation is disabled. This system is locked for import. Use the demo data endpoint (/api/v1/demo/load) instead."
        )
    
    # Apply rate limiting
    rate_limit_headers = apply_rate_limit(request, "/imports/{import_id}/confirm")
    
    # Validate import_id format (should be a valid UUID/hex string)
    try:
        validate_uuid(import_id, "import_id")
    except ValidationError as exc:
        raise HTTPException(status_code=422, detail=format_validation_error(exc.errors))
    
    try:
        result = confirm_import(db, import_id, confirmed_by=current_user.username)
        # Handle idempotency status codes
        status = result.get("status", "SUCCESS")
        if status == "ALREADY_CONFIRMED":
            # Idempotent retry - return 200 with ALREADY_CONFIRMED status
            response = result
        elif status in ("EXPIRED", "CANCELLED", "ARCHIVED"):
            raise HTTPException(status_code=410, detail=result.get("message", status))
        elif status == "CONFLICT":
            raise HTTPException(status_code=409, detail=result.get("message", "Conflict"))
        elif status == "FAILED":
            raise HTTPException(status_code=400, detail=result.get("message", "Confirmation failed"))
        elif status == "VALIDATION_FAILED":
            raise HTTPException(status_code=422, detail={"message": result.get("message", "Validation failed"), "errors": result.get("errors", [])})
        elif status == "SUCCESS":
            response = result
        else:
            # Unknown status, treat as success
            response = result
        
        # Add rate limit headers
        for key, value in rate_limit_headers.items():
            if isinstance(response, dict):
                response[key] = value
        return response
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except Exception:
        db.rollback()
        raise


# ==================== TRACEABILITY API ENDPOINTS (DI-H-004) ====================
# All endpoints require admin authentication

@router.get("/traceability/batches")
async def traceability_list_batches(
    request: Request,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    """
    List import batches with traceability summary.
    Admin only.
    """
    # Apply rate limiting
    rate_limit_headers = apply_rate_limit(request, "/traceability/batches")
    
    # Validate pagination
    limit, offset = validate_pagination(limit, offset)
    
    from mfd_dashboard.db.models import UploadBatch
    
    stmt = select(UploadBatch).order_by(UploadBatch.confirmed_at.desc().nullslast())
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    batches = db.execute(stmt.limit(limit).offset(offset)).scalars().all()
    
    response = {
        "total": total,
        "batches": [
            {
                "id": b.id,
                "import_id": b.import_id,
                "status": b.status,
                "import_status": b.import_status,
                "report_date": b.report_date.isoformat() if b.report_date else None,
                "uploaded_at": b.uploaded_at.isoformat() if b.uploaded_at else None,
                "confirmed_at": b.confirmed_at.isoformat() if b.confirmed_at else None,
                "confirmed_by": b.confirmed_by,
                "transaction_file_name": b.transaction_file_name,
                "transaction_hash": b.transaction_hash,
                "transaction_rows": b.transaction_rows,
                "transactions_imported": b.transactions_imported,
                "transaction_skipped": b.transaction_skipped,
                "transactions_unmatched": b.transactions_unmatched,
                "total_folio_aum": float(b.total_folio_aum) if b.total_folio_aum else None,
            }
            for b in batches
        ],
    }
    
    # Add rate limit headers
    for key, value in rate_limit_headers.items():
        response[key] = value
    return response


@router.get("/traceability/batches/{batch_id}/transactions")
async def traceability_transactions_by_batch(
    request: Request,
    batch_id: int,
    source_file: str | None = Query(None),
    duplicate_status: str | None = Query(None),
    quarantine_status: str | None = Query(None),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    """
    List transactions for a batch with traceability filters.
    Admin only.
    """
    # Apply rate limiting
    rate_limit_headers = apply_rate_limit(request, "/traceability/batches/{batch_id}/transactions")
    
    # Validate pagination
    limit, offset = validate_pagination(limit, offset)
    
    from mfd_dashboard.db.models import Transaction
    from sqlalchemy import func
    
    stmt = select(Transaction).where(Transaction.batch_id == batch_id)
    
    if source_file:
        if len(source_file) > 200:
            raise HTTPException(status_code=422, detail="source_file too long")
        stmt = stmt.where(Transaction.source_file == source_file)
    if duplicate_status:
        if len(duplicate_status) > 100:
            raise HTTPException(status_code=422, detail="duplicate_status too long")
        stmt = stmt.where(Transaction.duplicate_status == duplicate_status)
    if quarantine_status:
        if len(quarantine_status) > 100:
            raise HTTPException(status_code=422, detail="quarantine_status too long")
        stmt = stmt.where(Transaction.quarantine_status == quarantine_status)
    
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    stmt = stmt.order_by(Transaction.source_row.asc().nullslast()).limit(limit).offset(offset)
    transactions = db.execute(stmt).scalars().all()
    
    response = {
        "total": total,
        "transactions": [t.to_traceability_dict() for t in transactions],
    }
    
    # Add rate limit headers
    for key, value in rate_limit_headers.items():
        response[key] = value
    return response


@router.get("/traceability/transactions/{transaction_id}")
async def traceability_transaction_detail(
    request: Request,
    transaction_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    """
    Get full traceability details for a transaction.
    Admin only.
    """
    # Apply rate limiting
    rate_limit_headers = apply_rate_limit(request, "/traceability/transactions/{transaction_id}")
    
    from mfd_dashboard.db.models import Transaction, UploadBatch
    
    transaction = db.get(Transaction, transaction_id)
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    batch = db.get(UploadBatch, transaction.batch_id) if transaction.batch_id else None
    
    result = transaction.to_traceability_dict()
    if batch:
        result["batch"] = {
            "id": batch.id,
            "import_id": batch.import_id,
            "status": batch.status,
            "import_status": batch.import_status,
            "report_date": batch.report_date.isoformat() if batch.report_date else None,
            "uploaded_at": batch.uploaded_at.isoformat() if batch.uploaded_at else None,
            "confirmed_at": batch.confirmed_at.isoformat() if batch.confirmed_at else None,
            "confirmed_by": batch.confirmed_by,
            "transaction_file_name": batch.transaction_file_name,
            "transaction_hash": batch.transaction_hash,
            "client_file_name": batch.client_file_name,
            "client_hash": batch.client_hash,
            "folios_file_name": batch.folios_file_name,
            "folios_hash": batch.folios_hash,
            "portfolio_file_name": batch.portfolio_file_name,
            "portfolio_hash": batch.portfolio_hash,
        }
    
    # Add rate limit headers
    for key, value in rate_limit_headers.items():
        result[key] = value
    return result


@router.get("/traceability/batches/{batch_id}/source-files")
async def traceability_source_files(
    batch_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    """
    List source files for an import batch.
    Admin only.
    """
    from mfd_dashboard.db.models import UploadBatch, Transaction
    from sqlalchemy import func
    
    batch = db.get(UploadBatch, batch_id)
    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found")
    
    # Get distinct source files from transactions
    file_stats = db.execute(
        select(
            Transaction.source_file,
            func.count(Transaction.id).label("count"),
            func.min(Transaction.source_row).label("min_row"),
            func.max(Transaction.source_row).label("max_row"),
        )
        .where(Transaction.batch_id == batch_id)
        .group_by(Transaction.source_file)
    ).all()
    
    files = []
    for f in file_stats:
        files.append({
            "source_file": f.source_file,
            "transaction_count": f.count,
            "min_source_row": f.min_row,
            "max_source_row": f.max_row,
        })
    
    # Add batch-level file info
    batch_files = {
        "client_file": {
            "name": batch.client_file_name,
            "hash": batch.client_hash,
        },
        "folios_file": {
            "name": batch.folios_file_name,
            "hash": batch.folios_hash,
        },
        "portfolio_file": {
            "name": batch.portfolio_file_name,
            "hash": batch.portfolio_hash,
        },
        "transactions_file": {
            "name": batch.transaction_file_name,
            "hash": batch.transaction_hash,
        } if batch.transaction_file_name else None,
    }
    
    return {
        "batch_id": batch_id,
        "import_id": batch.import_id,
        "files": batch_files,
        "transaction_source_files": files,
    }


@router.get("/traceability/batches/{batch_id}/source-files/{source_file}/rows")
async def traceability_source_rows(
    batch_id: int,
    source_file: str,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    """
    List source rows for a specific source file in a batch.
    Admin only.
    """
    from mfd_dashboard.db.models import Transaction
    from sqlalchemy import func
    
    stmt = select(Transaction).where(
        Transaction.batch_id == batch_id,
        Transaction.source_file == source_file,
    ).order_by(Transaction.source_row.asc().nullslast())
    
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    transactions = db.execute(stmt.limit(limit).offset(offset)).scalars().all()
    
    return {
        "total": total,
        "batch_id": batch_id,
        "source_file": source_file,
        "rows": [
            {
                "transaction_id": t.id,
                "source_row": t.source_row,
                "source_sheet_name": t.source_sheet_name,
                "original_row_hash": t.original_row_hash,
                "transaction_identity_key": t.transaction_identity_key,
                "folio_number": t.normalized_folio_number,
                "scheme_name": t.source_folio_number,  # This might be the scheme
                "transaction_type": t.transaction_type,
                "transaction_date": t.transaction_date.isoformat() if t.transaction_date else None,
                "amount": float(t.amount) if t.amount else None,
                "duplicate_group_id": t.duplicate_group_id,
                "duplicate_ordinal": t.duplicate_ordinal,
                "duplicate_status": t.duplicate_status,
                "quarantine_status": t.quarantine_status,
                "orphan_reason": t.orphan_reason,
                "orphan_status": t.orphan_status,
            }
            for t in transactions
        ],
    }


@router.get("/traceability/batches/{batch_id}/duplicate-groups")
async def traceability_duplicate_groups(
    batch_id: int,
    status: str | None = Query(None),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    """
    List duplicate groups for a batch.
    Admin only.
    """
    from mfd_dashboard.db.models import DuplicateTransactionGroup
    from sqlalchemy import func
    
    stmt = select(DuplicateTransactionGroup).where(DuplicateTransactionGroup.batch_id == batch_id)
    if status:
        stmt = stmt.where(DuplicateTransactionGroup.status == status)
    
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    groups = db.execute(stmt.order_by(DuplicateTransactionGroup.detected_at.desc()).limit(limit).offset(offset)).scalars().all()
    
    return {
        "total": total,
        "groups": [
            {
                "group_id": g.group_id,
                "identity_key": g.identity_key,
                "size": g.size,
                "status": g.status,
                "resolution_action": g.resolution_action,
                "retained_source_row": g.retained_source_row,
                "detected_at": g.detected_at.isoformat() if g.detected_at else None,
                "resolved_at": g.resolved_at.isoformat() if g.resolved_at else None,
                "resolved_by": g.resolved_by.username if g.resolved_by else None,
                "resolution_note": g.resolution_note,
            }
            for g in groups
        ],
    }


@router.get("/traceability/duplicate-groups/{group_id}")
async def traceability_duplicate_group_detail(
    group_id: str,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    """
    Get duplicate group with all records.
    Admin only.
    """
    from mfd_dashboard.db.models import DuplicateTransactionGroup, DuplicateTransactionRecord
    
    group = db.scalar(
        select(DuplicateTransactionGroup).where(DuplicateTransactionGroup.group_id == group_id)
    )
    if not group:
        raise HTTPException(status_code=404, detail="Duplicate group not found")
    
    records = db.execute(
        select(DuplicateTransactionRecord)
        .where(DuplicateTransactionRecord.group_id == group_id)
        .order_by(DuplicateTransactionRecord.ordinal_in_group)
    ).scalars().all()
    
    return {
        "group": {
            "group_id": group.group_id,
            "batch_id": group.batch_id,
            "identity_key": group.identity_key,
            "size": group.size,
            "status": group.status,
            "resolution_action": group.resolution_action,
            "retained_source_row": group.retained_source_row,
            "detected_at": group.detected_at.isoformat() if group.detected_at else None,
            "resolved_at": group.resolved_at.isoformat() if group.resolved_at else None,
            "resolved_by": group.resolved_by.username if group.resolved_by else None,
            "resolution_note": group.resolution_note,
        },
        "records": [r.to_dict(mask_sensitive=False) for r in records],
    }


@router.get("/traceability/batches/{batch_id}/orphan-reports")
async def traceability_orphan_reports(
    batch_id: int,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    """
    List orphan reports for a batch.
    Admin only.
    """
    from mfd_dashboard.db.models import OrphanTransactionReport
    from sqlalchemy import func
    
    stmt = select(OrphanTransactionReport).where(OrphanTransactionReport.batch_id == batch_id)
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    reports = db.execute(stmt.order_by(OrphanTransactionReport.created_at.desc()).limit(limit).offset(offset)).scalars().all()
    
    return {
        "total": total,
        "reports": [r.to_dict(mask_sensitive=False) for r in reports],
    }


@router.get("/traceability/orphan-reports/{report_id}")
async def traceability_orphan_report_detail(
    report_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    """
    Get orphan report with full details.
    Admin only.
    """
    from mfd_dashboard.db.models import OrphanTransactionReport
    
    report = db.get(OrphanTransactionReport, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Orphan report not found")
    
    return report.to_dict(mask_sensitive=False)


# ==================== END TRACEABILITY ENDPOINTS ====================


@router.post("/demo/load")
def load_demo(
    replace: bool = Query(False, description="Replace existing local data."),
    db: Session = Depends(get_db),
    current_user = Depends(require_admin),
) -> dict:
    try:
        return load_demo_data(db, replace=replace)
    except DemoDataExistsError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except FileNotFoundError as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except Exception:
        db.rollback()
        raise
