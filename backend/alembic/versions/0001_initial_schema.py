"""initial schema

Revision ID: 0001
Revises:
Create Date: 2026-05-15 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "projects",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("description", sa.Text),
        sa.Column(
            "status",
            sa.Enum("draft", "generating", "ready", "rendering", "exported", "failed", name="projectstatus"),
            nullable=False,
            server_default="draft",
        ),
        sa.Column("premise", sa.Text),
        sa.Column("script", sa.JSON),
        sa.Column("visual_style", sa.JSON),
        sa.Column("export_url", sa.String(1024)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now(), nullable=False),
    )

    op.create_table(
        "characters",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("project_id", sa.String(36), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("role", sa.String(100)),
        sa.Column("appearance", sa.Text),
        sa.Column("visual_attributes", sa.JSON),
        sa.Column("personality", sa.Text),
        sa.Column("backstory", sa.Text),
        sa.Column("voice_profile", sa.JSON),
        sa.Column("reference_image_urls", sa.JSON),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now(), nullable=False),
    )
    op.create_index("ix_characters_project_id", "characters", ["project_id"])

    op.create_table(
        "scenes",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("project_id", sa.String(36), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("order", sa.Integer, nullable=False),
        sa.Column("title", sa.String(255)),
        sa.Column(
            "status",
            sa.Enum("pending", "prompt_ready", "generating", "complete", "failed", "override", name="scenestatus"),
            nullable=False,
            server_default="pending",
        ),
        sa.Column("description", sa.Text),
        sa.Column("dialogue", sa.JSON),
        sa.Column("action", sa.Text),
        sa.Column("location", sa.String(255)),
        sa.Column("time_of_day", sa.String(50)),
        sa.Column("weather", sa.String(100)),
        sa.Column("mood", sa.String(100)),
        sa.Column("camera_shot", sa.String(100)),
        sa.Column(
            "camera_movement",
            sa.Enum(
                "static", "pan_left", "pan_right", "tilt_up", "tilt_down",
                "zoom_in", "zoom_out", "dolly_in", "dolly_out", "tracking", "handheld",
                name="cameramovement",
            ),
        ),
        sa.Column("camera_angle", sa.String(100)),
        sa.Column("video_prompt", sa.Text),
        sa.Column("negative_prompt", sa.Text),
        sa.Column("clip_url", sa.String(1024)),
        sa.Column("duration_seconds", sa.Float),
        sa.Column("thumbnail_url", sa.String(1024)),
        sa.Column("generation_params", sa.JSON),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now(), nullable=False),
    )
    op.create_index("ix_scenes_project_id", "scenes", ["project_id"])

    op.create_table(
        "scene_characters",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("scene_id", sa.String(36), sa.ForeignKey("scenes.id", ondelete="CASCADE"), nullable=False),
        sa.Column("character_id", sa.String(36), sa.ForeignKey("characters.id", ondelete="CASCADE"), nullable=False),
        sa.Column("prominence", sa.String(50)),
        sa.Column("emotion", sa.String(100)),
    )
    op.create_index("ix_scene_characters_scene_id", "scene_characters", ["scene_id"])
    op.create_index("ix_scene_characters_character_id", "scene_characters", ["character_id"])

    op.create_table(
        "jobs",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("project_id", sa.String(36), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("scene_id", sa.String(36), sa.ForeignKey("scenes.id", ondelete="SET NULL")),
        sa.Column(
            "type",
            sa.Enum(
                "story_generation", "character_image", "scene_prompt",
                "video_generation", "voice_generation", "scene_render", "full_render",
                name="jobtype",
            ),
            nullable=False,
        ),
        sa.Column(
            "status",
            sa.Enum("queued", "running", "complete", "failed", "cancelled", "retrying", name="jobstatus"),
            nullable=False,
            server_default="queued",
        ),
        sa.Column("celery_task_id", sa.String(255)),
        sa.Column("external_job_id", sa.String(255)),
        sa.Column("progress", sa.Float),
        sa.Column("result_url", sa.String(1024)),
        sa.Column("error_message", sa.Text),
        sa.Column("retry_count", sa.Integer, server_default="0", nullable=False),
        sa.Column("input_payload", sa.JSON),
        sa.Column("output_payload", sa.JSON),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now(), nullable=False),
    )
    op.create_index("ix_jobs_project_id", "jobs", ["project_id"])
    op.create_index("ix_jobs_scene_id", "jobs", ["scene_id"])
    op.create_index("ix_jobs_celery_task_id", "jobs", ["celery_task_id"])

    op.create_table(
        "assets",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("project_id", sa.String(36), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column(
            "type",
            sa.Enum(
                "character_image", "environment_image", "video_clip",
                "audio_voice", "audio_music", "audio_sfx", "export",
                name="assettype",
            ),
            nullable=False,
        ),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("s3_key", sa.String(1024), nullable=False),
        sa.Column("mime_type", sa.String(100)),
        sa.Column("size_bytes", sa.Integer),
        sa.Column("prompt_hash", sa.String(64)),
        sa.Column("source_prompt", sa.Text),
        sa.Column("metadata", sa.JSON),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now(), nullable=False),
    )
    op.create_index("ix_assets_project_id", "assets", ["project_id"])
    op.create_index("ix_assets_prompt_hash", "assets", ["prompt_hash"])


def downgrade() -> None:
    op.drop_table("assets")
    op.drop_table("jobs")
    op.drop_table("scene_characters")
    op.drop_table("scenes")
    op.drop_table("characters")
    op.drop_table("projects")

    op.execute("DROP TYPE IF EXISTS assettype")
    op.execute("DROP TYPE IF EXISTS jobstatus")
    op.execute("DROP TYPE IF EXISTS jobtype")
    op.execute("DROP TYPE IF EXISTS cameramovement")
    op.execute("DROP TYPE IF EXISTS scenestatus")
    op.execute("DROP TYPE IF EXISTS projectstatus")
