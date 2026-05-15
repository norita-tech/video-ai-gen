from sqlalchemy import String, Text, JSON, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.base import TimestampMixin, uuid_pk
import enum


class ProjectStatus(str, enum.Enum):
    DRAFT = "draft"
    GENERATING = "generating"
    READY = "ready"
    RENDERING = "rendering"
    EXPORTED = "exported"
    FAILED = "failed"


class Project(Base, TimestampMixin):
    __tablename__ = "projects"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_pk)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    status: Mapped[ProjectStatus] = mapped_column(
        SAEnum(ProjectStatus), default=ProjectStatus.DRAFT, nullable=False
    )

    # The raw story premise the user entered
    premise: Mapped[str | None] = mapped_column(Text)

    # Full generated script as structured JSON
    script: Mapped[dict | None] = mapped_column(JSON)

    # Project-level visual style card — injected into every scene prompt
    visual_style: Mapped[dict | None] = mapped_column(JSON)
    # e.g. {"color_grade": "cinematic teal-orange", "aspect_ratio": "2.39:1",
    #        "film_grain": true, "lighting_style": "golden hour"}

    # Exported movie S3 key
    export_url: Mapped[str | None] = mapped_column(String(1024))

    # Relationships
    characters: Mapped[list["Character"]] = relationship(back_populates="project", cascade="all, delete-orphan")
    scenes: Mapped[list["Scene"]] = relationship(
        back_populates="project", cascade="all, delete-orphan", order_by="Scene.order"
    )
    assets: Mapped[list["Asset"]] = relationship(back_populates="project", cascade="all, delete-orphan")
    jobs: Mapped[list["Job"]] = relationship(back_populates="project", cascade="all, delete-orphan")
