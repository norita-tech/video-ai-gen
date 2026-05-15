from pydantic import BaseModel, Field
from typing import Any
from datetime import datetime
from app.models.project import ProjectStatus


class ProjectCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: str | None = None
    premise: str | None = None
    visual_style: dict[str, Any] | None = None


class ProjectUpdate(BaseModel):
    title: str | None = Field(None, min_length=1, max_length=255)
    description: str | None = None
    premise: str | None = None
    visual_style: dict[str, Any] | None = None


class ProjectResponse(BaseModel):
    id: str
    title: str
    description: str | None
    status: ProjectStatus
    premise: str | None
    visual_style: dict[str, Any] | None
    export_url: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class GenerateStoryRequest(BaseModel):
    premise: str = Field(..., min_length=10, max_length=2000)
    num_scenes: int = Field(default=5, ge=2, le=20)
    genre: str | None = None
    tone: str | None = None  # e.g. "dramatic", "comedic", "thriller"
    target_duration_minutes: int | None = Field(default=5, ge=1, le=60)
