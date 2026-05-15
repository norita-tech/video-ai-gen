from pydantic import BaseModel, Field
from typing import Any
from datetime import datetime
from app.models.scene import SceneStatus, CameraMovement


class DialogueLine(BaseModel):
    speaker: str
    line: str
    emotion: str | None = None


class SceneCharacterIn(BaseModel):
    character_id: str
    prominence: str | None = None  # lead, supporting, background
    emotion: str | None = None


class SceneCreate(BaseModel):
    order: int = Field(..., ge=0)
    title: str | None = None
    description: str | None = None
    dialogue: list[DialogueLine] | None = None
    action: str | None = None
    location: str | None = None
    time_of_day: str | None = None
    weather: str | None = None
    mood: str | None = None
    camera_shot: str | None = None
    camera_movement: CameraMovement | None = None
    camera_angle: str | None = None
    characters: list[SceneCharacterIn] | None = None


class SceneUpdate(BaseModel):
    order: int | None = Field(None, ge=0)
    title: str | None = None
    description: str | None = None
    dialogue: list[DialogueLine] | None = None
    action: str | None = None
    location: str | None = None
    time_of_day: str | None = None
    weather: str | None = None
    mood: str | None = None
    camera_shot: str | None = None
    camera_movement: CameraMovement | None = None
    camera_angle: str | None = None
    video_prompt: str | None = None  # allow manual prompt override


class SceneResponse(BaseModel):
    id: str
    project_id: str
    order: int
    title: str | None
    status: SceneStatus
    description: str | None
    dialogue: list[dict[str, Any]] | None
    action: str | None
    location: str | None
    time_of_day: str | None
    weather: str | None
    mood: str | None
    camera_shot: str | None
    camera_movement: CameraMovement | None
    camera_angle: str | None
    video_prompt: str | None
    clip_url: str | None
    duration_seconds: float | None
    thumbnail_url: str | None
    generation_params: dict[str, Any] | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
