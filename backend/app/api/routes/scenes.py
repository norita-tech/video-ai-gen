from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models import Scene, Job
from app.schemas.scene import SceneCreate, SceneUpdate, SceneResponse
from app.schemas.job import JobResponse
from app.services.scene.scene_service import SceneService
from app.services.video.video_service import VideoService
import uuid

router = APIRouter(prefix="/projects/{project_id}/scenes", tags=["scenes"])


@router.get("", response_model=list[SceneResponse])
async def list_scenes(project_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Scene).where(Scene.project_id == project_id).order_by(Scene.order)
    )
    return result.scalars().all()


@router.post("", response_model=SceneResponse, status_code=status.HTTP_201_CREATED)
async def create_scene(project_id: str, body: SceneCreate, db: AsyncSession = Depends(get_db)):
    data = body.model_dump(exclude={"characters"})
    scene = Scene(id=str(uuid.uuid4()), project_id=project_id, **data)
    db.add(scene)
    await db.flush()
    await db.refresh(scene)
    return scene


@router.get("/{scene_id}", response_model=SceneResponse)
async def get_scene(project_id: str, scene_id: str, db: AsyncSession = Depends(get_db)):
    scene = await db.get(Scene, scene_id)
    if not scene or scene.project_id != project_id:
        raise HTTPException(status_code=404, detail="Scene not found")
    return scene


@router.patch("/{scene_id}", response_model=SceneResponse)
async def update_scene(
    project_id: str, scene_id: str, body: SceneUpdate, db: AsyncSession = Depends(get_db)
):
    scene = await db.get(Scene, scene_id)
    if not scene or scene.project_id != project_id:
        raise HTTPException(status_code=404, detail="Scene not found")
    for field, value in body.model_dump(exclude_none=True).items():
        setattr(scene, field, value)
    await db.flush()
    await db.refresh(scene)
    return scene


@router.post("/{scene_id}/build-prompt", response_model=SceneResponse)
async def build_scene_prompt(project_id: str, scene_id: str, db: AsyncSession = Depends(get_db)):
    """Generate the video prompt for this scene using the LLM."""
    service = SceneService(db)
    scene = await service.build_video_prompt(scene_id)
    return scene


@router.post("/{scene_id}/generate-video", response_model=JobResponse, status_code=status.HTTP_202_ACCEPTED)
async def generate_video(project_id: str, scene_id: str, db: AsyncSession = Depends(get_db)):
    """Submit a video generation job for this scene."""
    service = VideoService(db)
    job = await service.submit_scene_generation(scene_id)
    return job


@router.post("/build-all-prompts", response_model=list[SceneResponse])
async def build_all_prompts(project_id: str, db: AsyncSession = Depends(get_db)):
    service = SceneService(db)
    return await service.build_all_prompts(project_id)
