from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from typing import Literal
from functools import lru_cache


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # App
    APP_NAME: str = "AI Movie Generator"
    ENV: Literal["development", "staging", "production"] = "development"
    DEBUG: bool = True
    SECRET_KEY: str = Field(..., min_length=32)
    API_V1_PREFIX: str = "/api/v1"

    # Database
    DATABASE_URL: str  # postgresql+asyncpg://user:pass@host/db

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # S3 / Storage
    S3_BUCKET: str = "ai-movie-assets"
    S3_REGION: str = "us-east-1"
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    S3_ENDPOINT_URL: str | None = None  # set for MinIO / local dev

    # AI Providers
    ANTHROPIC_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    RUNWAY_API_KEY: str = ""
    ELEVENLABS_API_KEY: str = ""

    # Active providers (swap without code changes)
    LLM_PROVIDER: Literal["anthropic", "openai"] = "anthropic"
    VIDEO_PROVIDER: Literal["runway", "kling", "pika"] = "runway"
    TTS_PROVIDER: Literal["elevenlabs", "openai"] = "elevenlabs"

    # LLM settings
    LLM_MODEL: str = "claude-sonnet-4-6"
    LLM_MAX_TOKENS: int = 8096

    # Video generation
    VIDEO_DEFAULT_DURATION: int = 5  # seconds per clip
    VIDEO_DEFAULT_RESOLUTION: str = "1920x1080"
    MAX_CONCURRENT_VIDEO_JOBS: int = 4

    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"

    # CORS
    ALLOWED_ORIGINS: list[str] = ["http://localhost:3000"]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
