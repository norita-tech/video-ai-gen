from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models import Scene, Job, JobType, JobStatus, SceneStatus
from app.providers.registry import get_video_provider
from app.core.config import settings
from app.core.logging import logger
import uuid


class VideoService:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db
        self._provider = get_video_provider()

    async def submit_scene_generation(self, scene_id: str) -> Job:
        """Submit a video generation job for a single scene."""
        result = await self._db.execute(select(Scene).where(Scene.id == scene_id))
        scene = result.scalar_one_or_none()
        if not scene:
            raise ValueError(f"Scene {scene_id} not found")
        if not scene.video_prompt:
            raise ValueError(f"Scene {scene_id} has no video_prompt — run build_video_prompt first")

        video_job = await self._provider.submit_generation(
            prompt=scene.video_prompt,
            negative_prompt=scene.negative_prompt,
            duration_seconds=settings.VIDEO_DEFAULT_DURATION,
            resolution=settings.VIDEO_DEFAULT_RESOLUTION,
            params=scene.generation_params or {},
        )

        job = Job(
            id=str(uuid.uuid4()),
            project_id=scene.project_id,
            scene_id=scene.id,
            type=JobType.VIDEO_GENERATION,
            status=JobStatus.RUNNING,
            external_job_id=video_job.external_job_id,
            progress=0.0,
            input_payload={
                "prompt": scene.video_prompt,
                "provider": video_job.provider,
            },
        )
        self._db.add(job)
        scene.status = SceneStatus.GENERATING

        logger.info("video_job_submitted", scene_id=scene_id, external_id=video_job.external_job_id)
        return job

    async def sync_job_status(self, job_id: str) -> Job:
        """Poll the provider and update job + scene status."""
        result = await self._db.execute(select(Job).where(Job.id == job_id))
        job = result.scalar_one_or_none()
        if not job:
            raise ValueError(f"Job {job_id} not found")
        if not job.external_job_id:
            raise ValueError(f"Job {job_id} has no external_job_id")

        provider_job = await self._provider.poll_job(job.external_job_id)
        job.progress = provider_job.progress

        if provider_job.status == "complete":
            job.status = JobStatus.COMPLETE
            job.result_url = provider_job.result_url
            job.output_payload = {"result_url": provider_job.result_url}
            if job.scene_id:
                scene_result = await self._db.execute(select(Scene).where(Scene.id == job.scene_id))
                scene = scene_result.scalar_one_or_none()
                if scene:
                    scene.clip_url = provider_job.result_url
                    scene.status = SceneStatus.COMPLETE

        elif provider_job.status == "failed":
            job.status = JobStatus.FAILED
            if job.scene_id:
                scene_result = await self._db.execute(select(Scene).where(Scene.id == job.scene_id))
                scene = scene_result.scalar_one_or_none()
                if scene:
                    scene.status = SceneStatus.FAILED

        return job
