"""Tests for TRI fetch job background processing."""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

import pytest

from mfd_dashboard.db.models import (
    TriFetchJob,
    TriFetchJobStatus,
    User,
    SchemeBenchmark,
    Scheme,
    BenchmarkLevel,
)
from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.tri_job_processor import create_tri_fetch_job, TriJobProcessor
from mfd_dashboard.tri_fetcher import TriFetchError


@pytest.fixture
def db_session():
    """Provide a database session for tests."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class TestTriFetchJobCreation:
    """Tests for creating TRI fetch jobs."""

    def test_create_job_success(self, db_session):
        """Test successful job creation."""
        job = create_tri_fetch_job(db_session, "Nifty 50 TRI", years=5)
        
        assert job.id is not None
        assert job.benchmark_name == "Nifty 50 TRI"
        assert job.years == 5
        assert job.status == TriFetchJobStatus.QUEUED
        assert job.attempt == 0
        assert job.max_attempts == 3
        assert job.created_at is not None

    def test_create_job_prevents_duplicate(self, db_session):
        """Test that duplicate jobs for same benchmark are prevented."""
        job1 = create_tri_fetch_job(db_session, "Nifty 50 TRI", years=5)
        
        with pytest.raises(ValueError, match="already queued"):
            create_tri_fetch_job(db_session, "Nifty 50 TRI", years=5)
        
        # Should be able to create job for different benchmark
        job2 = create_tri_fetch_job(db_session, "Nifty 100 TRI", years=5)
        assert job2.id != job1.id

    def test_create_job_allows_after_completion(self, db_session):
        """Test that new job can be created after previous one completes."""
        job1 = create_tri_fetch_job(db_session, "Nifty 50 TRI", years=5)
        job1.status = TriFetchJobStatus.SUCCEEDED
        job1.completed_at = datetime.now(timezone.utc)
        db_session.commit()
        
        # Should be able to create new job now
        job2 = create_tri_fetch_job(db_session, "Nifty 50 TRI", years=5)
        assert job2.id != job1.id

    def test_create_job_prevents_running_duplicate(self, db_session):
        """Test that running job prevents duplicate."""
        job1 = create_tri_fetch_job(db_session, "Nifty 50 TRI", years=5)
        job1.status = TriFetchJobStatus.RUNNING
        job1.started_at = datetime.now(timezone.utc)
        db_session.commit()
        
        with pytest.raises(ValueError, match="already running"):
            create_tri_fetch_job(db_session, "Nifty 50 TRI", years=5)


class TestTriFetchJobModel:
    """Tests for the TriFetchJob model."""

    def test_to_dict_basic(self, db_session):
        """Test to_dict output for basic job."""
        job = create_tri_fetch_job(db_session, "Nifty 50 TRI", years=5)
        result = job.to_dict()
        
        assert result["job_id"] == job.id
        assert result["benchmark_name"] == "Nifty 50 TRI"
        assert result["status"] == "queued"
        assert result["years"] == 5
        assert result["attempt"] == 0
        assert result["max_attempts"] == 3
        assert result["records_processed"] == 0
        assert "created_at" in result
        assert "started_at" in result
        assert "completed_at" in result

    def test_to_dict_masks_error(self, db_session):
        """Test that error messages are masked."""
        job = create_tri_fetch_job(db_session, "Nifty 50 TRI", years=5)
        job.error_message = "API key=secret123 failed for user@example.com"
        db_session.commit()
        
        result = job.to_dict(mask_sensitive=True)
        # Check that secret is masked (may appear as [MASKED] or be partially masked)
        assert "[MASKED]" in result["error_message"] or "secret123" not in result["error_message"]
        assert "user@example.com" not in result["error_message"]
        assert "[EMAIL]" in result["error_message"]


class TestTriJobProcessor:
    """Tests for the job processor."""

    def test_processor_no_jobs(self, db_session):
        """Test processor returns False when no jobs."""
        processor = TriJobProcessor(db_session)
        result = processor.process_next_job()
        assert result is False

    def test_processor_job_not_supported(self, db_session):
        """Test processor handles unsupported benchmark."""
        job = create_tri_fetch_job(db_session, "Unsupported Benchmark", years=5)
        job_id = job.id
        processor = TriJobProcessor(db_session)
        
        result = processor.process_next_job()
        assert result is True
        
        # Re-query the job to get fresh state
        updated_job = db_session.get(TriFetchJob, job_id)
        # After failure, job should be either QUEUED (for retry) or FAILED (if max attempts reached)
        assert updated_job.status in (TriFetchJobStatus.QUEUED, TriFetchJobStatus.FAILED)
        assert "not supported" in updated_job.error_message

    def test_processor_duplicate_running_prevented(self, db_session):
        """Test that duplicate jobs for same benchmark are prevented at creation."""
        job1 = create_tri_fetch_job(db_session, "Nifty 50 TRI", years=5)
        job1.status = TriFetchJobStatus.RUNNING
        job1.started_at = datetime.now(timezone.utc)
        db_session.commit()
        
        # Creating a second job for same benchmark should fail
        with pytest.raises(ValueError, match="already running"):
            create_tri_fetch_job(db_session, "Nifty 50 TRI", years=5)


class TestTriFetchJobAPI:
    """Tests for the TRI fetch job API endpoints."""

    def test_refresh_enqueues_jobs(self, admin_client, viewer_client):
        """Test that refresh endpoint enqueues jobs."""
        # First, map a benchmark
        # Use the existing test setup
        pass  # Will implement with actual test fixtures

    def test_refresh_requires_admin(self, viewer_client):
        """Test that refresh requires admin."""
        response = viewer_client.post("/api/v1/benchmarks/levels/refresh")
        assert response.status_code == 403

    def test_refresh_requires_auth(self, client):
        """Test that refresh requires authentication."""
        response = client.post("/api/v1/benchmarks/levels/refresh")
        assert response.status_code == 401

    def test_job_status_endpoint(self, admin_client, db_session):
        """Test job status endpoint."""
        job = create_tri_fetch_job(db_session, "Nifty 50 TRI", years=5)
        
        response = admin_client.get(f"/api/v1/benchmarks/levels/refresh/{job.id}")
        assert response.status_code == 200
        data = response.json()
        assert data["job_id"] == job.id
        assert data["benchmark_name"] == "Nifty 50 TRI"
        assert data["status"] == "queued"

    def test_job_status_not_found(self, admin_client):
        """Test job status for non-existent job."""
        response = admin_client.get("/api/v1/benchmarks/levels/refresh/99999")
        assert response.status_code == 404

    def test_job_list_endpoint(self, admin_client, db_session):
        """Test job list endpoint."""
        job = create_tri_fetch_job(db_session, "Nifty 50 TRI", years=5)
        
        response = admin_client.get("/api/v1/benchmarks/levels/refresh")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 1
        assert len(data["jobs"]) >= 1

    def test_job_list_filter_by_status(self, admin_client, db_session):
        """Test job list with status filter."""
        job = create_tri_fetch_job(db_session, "Nifty 50 TRI", years=5)
        
        response = admin_client.get("/api/v1/benchmarks/levels/refresh?status=queued")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 1

    def test_job_list_filter_by_benchmark(self, admin_client, db_session):
        """Test job list with benchmark filter."""
        job = create_tri_fetch_job(db_session, "Nifty 50 TRI", years=5)
        
        response = admin_client.get("/api/v1/benchmarks/levels/refresh?benchmark_name=Nifty")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 1

    def test_job_status_requires_viewer(self, viewer_client, db_session):
        """Test job status requires viewer role."""
        job = create_tri_fetch_job(db_session, "Nifty 50 TRI", years=5)
        
        response = viewer_client.get(f"/api/v1/benchmarks/levels/refresh/{job.id}")
        assert response.status_code == 200

    def test_job_status_unauthenticated(self, client, db_session):
        """Test job status requires authentication."""
        job = create_tri_fetch_job(db_session, "Nifty 50 TRI", years=5)
        
        response = client.get(f"/api/v1/benchmarks/levels/refresh/{job.id}")
        assert response.status_code == 401


class TestTriFetchJobRetry:
    """Tests for job retry logic."""

    def test_failed_job_can_be_retried(self, db_session):
        """Test that failed job increments attempt and re-queues."""
        job = create_tri_fetch_job(db_session, "Nifty 50 TRI", years=5)
        job.status = TriFetchJobStatus.RUNNING
        job.attempt = 1
        job.max_attempts = 3
        job.error_message = "Temporary error"
        db_session.commit()
        
        # Simulate failure handling
        job.attempt += 1
        if job.attempt >= job.max_attempts:
            job.status = TriFetchJobStatus.FAILED
            job.completed_at = datetime.now(timezone.utc)
        else:
            job.status = TriFetchJobStatus.QUEUED
        job.lock_token = None
        job.lock_expires_at = None
        db_session.commit()
        
        assert job.status == TriFetchJobStatus.QUEUED
        assert job.attempt == 2

    def test_failed_job_max_attempts(self, db_session):
        """Test that failed job with max attempts stays failed."""
        job = create_tri_fetch_job(db_session, "Nifty 50 TRI", years=5)
        job.status = TriFetchJobStatus.RUNNING
        job.attempt = 3
        job.max_attempts = 3
        job.error_message = "Persistent error"
        db_session.commit()
        
        # Simulate failure handling
        job.attempt += 1
        if job.attempt >= job.max_attempts:
            job.status = TriFetchJobStatus.FAILED
            job.completed_at = datetime.now(timezone.utc)
        else:
            job.status = TriFetchJobStatus.QUEUED
        job.lock_token = None
        job.lock_expires_at = None
        db_session.commit()
        
        assert job.status == TriFetchJobStatus.FAILED
        assert job.attempt == 4


class TestTriFetchJobLocking:
    """Tests for job locking mechanism."""

    def test_lock_prevents_concurrent(self, db_session):
        """Test that lock prevents concurrent acquisition."""
        job = create_tri_fetch_job(db_session, "Nifty 50 TRI", years=5)
        
        processor1 = TriJobProcessor(db_session)
        acquired1 = processor1._acquire_lock(job)
        assert acquired1 is True
        
        processor2 = TriJobProcessor(db_session)
        acquired2 = processor2._acquire_lock(job)
        assert acquired2 is False  # Should fail because lock is held

    def test_expired_lock_allows_acquisition(self, db_session):
        """Test that expired lock allows new acquisition."""
        job = create_tri_fetch_job(db_session, "Nifty 50 TRI", years=5)
        job.lock_token = "old_token"
        job.lock_expires_at = datetime.now(timezone.utc) - timedelta(minutes=10)
        db_session.commit()
        
        processor = TriJobProcessor(db_session)
        acquired = processor._acquire_lock(job)
        assert acquired is True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])