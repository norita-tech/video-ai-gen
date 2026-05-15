import asyncio
from celery import Task
from app.workers.celery_app import celery_app
from app.core.logging import logger


def run_async(coro):
    """Run an async coroutine from a sync Celery task."""
    return asyncio.get_event_loop().run_until_complete(coro)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=30, name="app.workers.tasks.generate_video_clip")
def generate_video_clip(self: Task, job_id: str, scene_id: str) -> dict:
    """
    Long-running task: polls AI provider until video clip is ready.
    Runs on the 'video' queue with limited concurrency.
    """
    from app.core.database import AsyncSessionLocal
    from app.services.video.video_service import VideoService
    from app.models import JobStatus

    async def _run():
        async with AsyncSessionLocal() as db:
            service = VideoService(db)
            while True:
                job = await service.sync_job_status(job_id)
                if job.status in (JobStatus.COMPLETE, JobStatus.FAILED, JobStatus.CANCELLED):
                    await db.commit()
                    return {"status": job.status.value, "result_url": job.result_url}
                await asyncio.sleep(10)

    try:
        return run_async(_run())
    except Exception as exc:
        logger.error("generate_video_clip_failed", job_id=job_id, error=str(exc))
        raise self.retry(exc=exc)


@celery_app.task(name="app.workers.tasks.generate_story_async")
def generate_story_async(project_id: str, request_data: dict) -> dict:
    from app.core.database import AsyncSessionLocal
    from app.services.story.story_service import StoryService
    from app.schemas.project import GenerateStoryRequest

    async def _run():
        async with AsyncSessionLocal() as db:
            service = StoryService(db)
            request = GenerateStoryRequest(**request_data)
            job = await service.generate_story(project_id, request)
            await db.commit()
            return {"job_id": job.id, "status": job.status.value}

    return run_async(_run())
