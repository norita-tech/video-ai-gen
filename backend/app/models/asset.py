from sqlalchemy import String, Text, JSON, ForeignKey, Integer, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.base import TimestampMixin, uuid_pk
import enum


class AssetType(str, enum.Enum):
    CHARACTER_IMAGE = "character_image"
    ENVIRONMENT_IMAGE = "environment_image"
    VIDEO_CLIP = "video_clip"
    AUDIO_VOICE = "audio_voice"
    AUDIO_MUSIC = "audio_music"
    AUDIO_SFX = "audio_sfx"
    EXPORT = "export"


class Asset(Base, TimestampMixin):
    __tablename__ = "assets"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_pk)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), nullable=False, index=True)

    type: Mapped[AssetType] = mapped_column(SAEnum(AssetType), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)

    # S3 key (relative, not full URL — reconstructed at serve time)
    s3_key: Mapped[str] = mapped_column(String(1024), nullable=False)
    mime_type: Mapped[str | None] = mapped_column(String(100))
    size_bytes: Mapped[int | None] = mapped_column(Integer)

    # Prompt hash for cache lookups — avoid regenerating identical assets
    prompt_hash: Mapped[str | None] = mapped_column(String(64), index=True)
    source_prompt: Mapped[str | None] = mapped_column(Text)

    metadata: Mapped[dict | None] = mapped_column(JSON)

    # Relationships
    project: Mapped["Project"] = relationship(back_populates="assets")
