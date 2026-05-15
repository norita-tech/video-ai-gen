from sqlalchemy import String, Text, JSON, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.base import TimestampMixin, uuid_pk


class Character(Base, TimestampMixin):
    __tablename__ = "characters"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_pk)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), nullable=False, index=True)

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str | None] = mapped_column(String(100))  # protagonist, antagonist, supporting

    # Natural-language appearance description — injected into every scene prompt where this char appears
    appearance: Mapped[str | None] = mapped_column(Text)
    # e.g. "tall woman, early 30s, short auburn hair, freckles, green eyes, athletic build"

    # Structured visual attributes for prompt templating
    visual_attributes: Mapped[dict | None] = mapped_column(JSON)
    # e.g. {"age": 32, "hair": "short auburn", "eyes": "green", "style": "business casual"}

    # Personality & story role
    personality: Mapped[str | None] = mapped_column(Text)
    backstory: Mapped[str | None] = mapped_column(Text)

    # Voice profile for TTS generation
    voice_profile: Mapped[dict | None] = mapped_column(JSON)
    # e.g. {"provider": "elevenlabs", "voice_id": "xyz", "stability": 0.75, "pitch": "mid"}

    # Reference image S3 keys — used to maintain visual consistency across scenes
    reference_image_urls: Mapped[list | None] = mapped_column(JSON, default=list)

    # Relationships
    project: Mapped["Project"] = relationship(back_populates="characters")
    scene_characters: Mapped[list["SceneCharacter"]] = relationship(back_populates="character")
