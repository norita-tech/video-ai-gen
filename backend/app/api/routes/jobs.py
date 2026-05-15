from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models import Job
from app.schemas.job import JobResponse
from app.services.video.video_service import VideoService

router = APIRouter(prefix="/projects/{project_id}/jobs", tags=["jobs"])


@router.get("", response_model=list[JobResponse])
async def list_jobs(project_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Job).where(Job.project_id == project_id).order_by(Job.created_at.desc())
    )
    return result.scalars().all()


@router.get("/{job_id}", response_model=JobResponse)
async def get_job(project_id: str, job_id: str, db: AsyncSession = Depends(get_db)):
    job = await db.get(Job, job_id)
    if not job or job.project_id != project_id:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@router.post("/{job_id}/sync", response_model=JobResponse)
async def sync_job(project_id: str, job_id: str, db: AsyncSession = Depends(get_db)):
    """Poll the AI provider and refresh job + scene status."""
    job = await db.get(Job, job_id)
    if not job or job.project_id != project_id:
        raise HTTPException(status_code=404, detail="Job not found")
    service = VideoService(db)
    return await service.sync_job_status(job_id)
