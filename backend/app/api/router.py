from fastapi import APIRouter
from app.api.routes import projects, scenes, characters, jobs

api_router = APIRouter()
api_router.include_router(projects.router)
api_router.include_router(scenes.router)
api_router.include_router(characters.router)
api_router.include_router(jobs.router)
