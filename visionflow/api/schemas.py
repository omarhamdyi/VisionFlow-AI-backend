from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class JobStatus(str, Enum):
    """Allowed lifecycle states for a video processing job."""

    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class JobCreate(BaseModel):
    """Request payload for creating a new video processing job."""

    title: str = Field(..., min_length=3, max_length=120, examples=["Main Gate Camera Clip"])
    video_source: str = Field(..., min_length=1, examples=["samples/street.mp4"])
    description: str | None = Field(default=None, max_length=500)


class JobUpdate(BaseModel):
    """Request payload for partially updating an existing job."""

    title: str | None = Field(default=None, min_length=3, max_length=120)
    video_source: str | None = Field(default=None, min_length=1)
    description: str | None = Field(default=None, max_length=500)
    status: JobStatus | None = None


class JobResponse(BaseModel):
    """Response payload representing a single video processing job."""

    id: int
    title: str
    video_source: str
    description: str | None = None
    status: JobStatus
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class JobListResponse(BaseModel):
    """Paginated response payload for listing jobs."""

    total: int
    limit: int
    offset: int
    items: list[JobResponse]
