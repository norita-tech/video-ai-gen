from pydantic import BaseModel
from typing import Any
from datetime import datetime
from app.models.job import JobType, JobStatus


class JobResponse(BaseModel):
    id: str
    project_id: str
    scene_id: str | None
    type: JobType
    status: JobStatus
    celery_task_id: str | None
    progress: float | None
    result_url: str | None
    error_message: str | None
    retry_count: int
    input_payload: dict[str, Any] | None
    output_payload: dict[str, Any] | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
