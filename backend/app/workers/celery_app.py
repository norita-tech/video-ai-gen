from celery import Celery
from app.core.config import settings

celery_app = Celery(
    "ai_movie",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.workers.tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    worker_concurrency=settings.MAX_CONCURRENT_VIDEO_JOBS,
    task_routes={
        "app.workers.tasks.generate_video_clip": {"queue": "video"},
        "app.workers.tasks.poll_video_jobs": {"queue": "polling"},
        "app.workers.tasks.generate_story_async": {"queue": "story"},
    },
)
