from sqlalchemy import String, Text, JSON, Integer, ForeignKey, Enum as SAEnum, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.base import TimestampMixin, uuid_pk
import enum


class SceneStatus(str, enum.Enum):
    PENDING = "pending"
    PROMPT_READY = "prompt_ready"
    GENERATING = "generating"
    COMPLETE = "complete"
    FAILED = "failed"
    OVERRIDE = "override"  # user manually replaced the clip


class CameraMovement(str, enum.Enum):
    STATIC = "static"
    PAN_LEFT = "pan_left"
    PAN_RIGHT = "pan_right"
    TILT_UP = "tilt_up"
    TILT_DOWN = "tilt_down"
    ZOOM_IN = "zoom_in"
    ZOOM_OUT = "zoom_out"
    DOLLY_IN = "dolly_in"
    DOLLY_OUT = "dolly_out"
    TRACKING = "tracking"
    HANDHELD = "handheld"


class Scene(Base, TimestampMixin):
    __tablename__ = "scenes"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_pk)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), nullable=False, index=True)

    order: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str | None] = mapped_column(String(255))
    status: Mapped[SceneStatus] = mapped_column(
        SAEnum(SceneStatus), default=SceneStatus.PENDING, nullable=False
    )

    # Story content
    description: Mapped[str | None] = mapped_column(Text)   # what happens in this scene
    dialogue: Mapped[dict | None] = mapped_column(JSON)      # [{speaker, line, emotion}]
    action: Mapped[str | None] = mapped_column(Text)         # physical action / blocking

    # Environment
    location: Mapped[str | None] = mapped_column(String(255))
    time_of_day: Mapped[str | None] = mapped_column(String(50))
    weather: Mapped[str | None] = mapped_column(String(100))
    mood: Mapped[str | None] = mapped_column(String(100))

    # Camera
    camera_shot: Mapped[str | None] = mapped_column(String(100))  # close-up, wide, medium
    camera_movement: Mapped[CameraMovement | None] = mapped_column(SAEnum(CameraMovement))
    camera_angle: Mapped[str | None] = mapped_column(String(100))  # eye-level, low-angle, bird's-eye

    # Generated video prompt (built by Scene Engine)
    video_prompt: Mapped[str | None] = mapped_column(Text)
    negative_prompt: Mapped[str | None] = mapped_column(Text)

    # Output
    clip_url: Mapped[str | None] = mapped_column(String(1024))   # S3 key of generated clip
    duration_seconds: Mapped[float | None] = mapped_column(Float)
    thumbnail_url: Mapped[str | None] = mapped_column(String(1024))

    # Generation metadata for reproducibility
    generation_params: Mapped[dict | None] = mapped_column(JSON)
    # e.g. {"seed": 42, "provider": "runway", "model": "gen3", "steps": 50}

    # Relationships
    project: Mapped["Project"] = relationship(back_populates="scenes")
    scene_characters: Mapped[list["SceneCharacter"]] = relationship(
        back_populates="scene", cascade="all, delete-orphan"
    )
    jobs: Mapped[list["Job"]] = relationship(back_populates="scene")


class SceneCharacter(Base):
    """Association table: which characters appear in which scene."""
    __tablename__ = "scene_characters"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_pk)
    scene_id: Mapped[str] = mapped_column(ForeignKey("scenes.id"), nullable=False, index=True)
    character_id: Mapped[str] = mapped_column(ForeignKey("characters.id"), nullable=False, index=True)

    # How prominent is this character in the scene
    prominence: Mapped[str | None] = mapped_column(String(50))  # lead, supporting, background
    emotion: Mapped[str | None] = mapped_column(String(100))

    scene: Mapped["Scene"] = relationship(back_populates="scene_characters")
    character: Mapped["Character"] = relationship(back_populates="scene_characters")
