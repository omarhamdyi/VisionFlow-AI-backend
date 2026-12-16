from __future__ import annotations

import logging
from typing import Literal

from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from visionflow.api.schemas import (
    JobCreate,
    JobListResponse,
    JobResponse,
    JobStatus,
    JobUpdate,
)
from visionflow.core.logging import setup_logging
from visionflow.db.models import Job
from visionflow.db.session import get_db

setup_logging()
logger = logging.getLogger("api")

app = FastAPI(
    title="VisionFlow API",
    description="AI Video Processing Backend Pipeline",
    version="0.1.0",
)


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
def create_job(payload: JobCreate, db: Session = Depends(get_db)) -> Job:
    """Create a new video processing job with initial status `pending`."""
    job = Job(
        title=payload.title,
        video_source=payload.video_source,
        description=payload.description,
        status=JobStatus.PENDING.value,
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    logger.info("Created job id=%s title=%r", job.id, job.title)
    return job


@app.get("/api/v1/jobs", response_model=JobListResponse, tags=["Jobs"])
def list_jobs(
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    job_status: JobStatus | None = Query(default=None, alias="status"),
    sort: Literal["asc", "desc"] = Query(default="desc"),
    db: Session = Depends(get_db),
) -> JobListResponse:
    """List jobs with pagination, optional status filtering, and created_at sorting."""
    filters = []
    if job_status is not None:
        filters.append(Job.status == job_status.value)

    count_stmt = select(func.count(Job.id)).where(*filters)
    total = db.scalar(count_stmt) or 0

    order_col = Job.created_at.desc() if sort == "desc" else Job.created_at.asc()
    stmt = select(Job).where(*filters).order_by(order_col).offset(offset).limit(limit)
    items = list(db.scalars(stmt).all())

    return JobListResponse(
        total=total,
        limit=limit,
        offset=offset,
        items=[JobResponse.model_validate(item) for item in items],
    )


@app.get("/api/v1/jobs/{job_id}", response_model=JobResponse, tags=["Jobs"])
def get_job(job_id: int, db: Session = Depends(get_db)) -> Job:
    """Retrieve a single job by its ID."""
    job = db.get(Job, job_id)
    if job is None:
        logger.warning("Job not found id=%s", job_id)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job with id={job_id} not found",
        )
    return job


@app.patch("/api/v1/jobs/{job_id}", response_model=JobResponse, tags=["Jobs"])
def update_job(job_id: int, payload: JobUpdate, db: Session = Depends(get_db)) -> Job:
    """Partially update fields of an existing job."""
    job = db.get(Job, job_id)
    if job is None:
        logger.warning("Cannot update missing job id=%s", job_id)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job with id={job_id} not found",
        )

    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        if isinstance(value, JobStatus):
            value = value.value
        setattr(job, field, value)

    db.commit()
    db.refresh(job)
    logger.info("Updated job id=%s fields=%s", job.id, list(updates.keys()))
    return job


@app.delete(
    "/api/v1/jobs/{job_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Jobs"],
)
def delete_job(job_id: int, db: Session = Depends(get_db)) -> None:
    """Delete a job by its ID."""
    job = db.get(Job, job_id)
    if job is None:
        logger.warning("Cannot delete missing job id=%s", job_id)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job with id={job_id} not found",
        )

    db.delete(job)
    db.commit()
    logger.info("Deleted job id=%s", job_id)
