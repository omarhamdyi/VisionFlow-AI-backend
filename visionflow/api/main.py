from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal

from fastapi import FastAPI, HTTPException, Query, status

from visionflow.api.schemas import (
    JobCreate,
    JobListResponse,
    JobResponse,
    JobStatus,
    JobUpdate,
)

app = FastAPI(
    title="VisionFlow API",
    description="AI Video Processing Backend Pipeline",
    version="0.1.0",
)

# Temporary in-memory store (will be replaced by PostgreSQL in the next step)
_jobs_db: dict[int, JobResponse] = {}
_next_id = 1


@app.get("/health", tags=["Health"])
def health_check() -> dict[str, str]:
    """Verify that the API service is running."""
    return {"status": "ok"}


@app.post(
    "/api/v1/jobs",
    response_model=JobResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Jobs"],
)
def create_job(payload: JobCreate) -> JobResponse:
    """Create a new video processing job with initial status `pending`."""
    global _next_id
    job = JobResponse(
        id=_next_id,
        title=payload.title,
        video_source=payload.video_source,
        description=payload.description,
        status=JobStatus.PENDING,
        created_at=datetime.now(timezone.utc),
    )
    _jobs_db[_next_id] = job
    _next_id += 1
    return job


@app.get("/api/v1/jobs", response_model=JobListResponse, tags=["Jobs"])
def list_jobs(
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    job_status: JobStatus | None = Query(default=None, alias="status"),
    sort: Literal["asc", "desc"] = Query(default="desc"),
) -> JobListResponse:
    """List jobs with pagination, optional status filtering, and created_at sorting."""
    jobs = list(_jobs_db.values())

    if job_status is not None:
        jobs = [job for job in jobs if job.status == job_status]

    jobs.sort(key=lambda job: job.created_at, reverse=(sort == "desc"))
    total = len(jobs)
    paginated = jobs[offset : offset + limit]

    return JobListResponse(total=total, limit=limit, offset=offset, items=paginated)


@app.get("/api/v1/jobs/{job_id}", response_model=JobResponse, tags=["Jobs"])
def get_job(job_id: int) -> JobResponse:
    """Retrieve a single job by its ID."""
    job = _jobs_db.get(job_id)
    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job with id={job_id} not found",
        )
    return job


@app.patch("/api/v1/jobs/{job_id}", response_model=JobResponse, tags=["Jobs"])
def update_job(job_id: int, payload: JobUpdate) -> JobResponse:
    """Partially update fields of an existing job."""
    existing = _jobs_db.get(job_id)
    if existing is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job with id={job_id} not found",
        )

    updates = payload.model_dump(exclude_unset=True)
    updated = existing.model_copy(update=updates)
    _jobs_db[job_id] = updated
    return updated


@app.delete(
    "/api/v1/jobs/{job_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Jobs"],
)
def delete_job(job_id: int) -> None:
    """Delete a job by its ID."""
    if job_id not in _jobs_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job with id={job_id} not found",
        )
    del _jobs_db[job_id]