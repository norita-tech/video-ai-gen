from sqlalchemy import String, Text, JSON, ForeignKey, Enum as SAEnum, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.base import TimestampMixin, uuid_pk
import enum


class JobType(str, enum.Enum):
    STORY_GENERATION = "story_generation"
    CHARACTER_IMAGE = "character_image"
    SCENE_PROMPT = "scene_prompt"
    VIDEO_GENERATION = "video_generation"
    VOICE_GENERATION = "voice_generation"
    SCENE_RENDER = "scene_render"
    FULL_RENDER = "full_render"


class JobStatus(str, enum.Enum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETE = "complete"
    FAILED = "failed"
    CANCELLED = "cancelled"
    RETRYING = "retrying"


class Job(Base, TimestampMixin):
    __tablename__ = "jobs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_pk)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), nullable=False, index=True)
    scene_id: Mapped[str | None] = mapped_column(ForeignKey("scenes.id"), index=True)

    type: Mapped[JobType] = mapped_column(SAEnum(JobType), nullable=False)
    status: Mapped[JobStatus] = mapped_column(
        SAEnum(JobStatus), default=JobStatus.QUEUED, nullable=False
    )

    # Celery task ID for tracking
    celery_task_id: Mapped[str | None] = mapped_column(String(255), index=True)

    # Provider-side job ID (e.g. Runway job id)
    external_job_id: Mapped[str | None] = mapped_column(String(255))

    progress: Mapped[float | None] = mapped_column(Float)  # 0.0 – 1.0
    result_url: Mapped[str | None] = mapped_column(String(1024))
    error_message: Mapped[str | None] = mapped_column(Text)
    retry_count: Mapped[int] = mapped_column(default=0)

    input_payload: Mapped[dict | None] = mapped_column(JSON)
    output_payload: Mapped[dict | None] = mapped_column(JSON)

    # Relationships
    project: Mapped["Project"] = relationship(back_populates="jobs")
    scene: Mapped["Scene | None"] = relationship(back_populates="jobs")
