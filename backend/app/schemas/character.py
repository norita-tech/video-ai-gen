from pydantic import BaseModel, Field
from typing import Any
from datetime import datetime


class VoiceProfile(BaseModel):
    provider: str = "elevenlabs"
    voice_id: str | None = None
    stability: float = Field(default=0.75, ge=0.0, le=1.0)
    similarity_boost: float = Field(default=0.75, ge=0.0, le=1.0)
    style: float = Field(default=0.0, ge=0.0, le=1.0)
    pitch: str | None = None  # "low", "mid", "high"


class CharacterCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    role: str | None = None
    appearance: str | None = None
    visual_attributes: dict[str, Any] | None = None
    personality: str | None = None
    backstory: str | None = None
    voice_profile: VoiceProfile | None = None


class CharacterUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255)
    role: str | None = None
    appearance: str | None = None
    visual_attributes: dict[str, Any] | None = None
    personality: str | None = None
    backstory: str | None = None
    voice_profile: VoiceProfile | None = None


class CharacterResponse(BaseModel):
    id: str
    project_id: str
    name: str
    role: str | None
    appearance: str | None
    visual_attributes: dict[str, Any] | None
    personality: str | None
    backstory: str | None
    voice_profile: dict[str, Any] | None
    reference_image_urls: list[str] | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
