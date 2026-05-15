from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.models import Scene, SceneCharacter, Character, Project, SceneStatus
from app.providers.registry import get_llm_provider
from app.core.logging import logger


class SceneService:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db
        self._llm = get_llm_provider()

    async def build_video_prompt(self, scene_id: str) -> Scene:
        """
        Loads scene + its characters, calls LLM to build a video generation prompt,
        saves back to the scene. Returns the updated scene.
        """
        scene = await self._load_scene_with_characters(scene_id)
        project = await self._db.get(Project, scene.project_id)

        char_dicts = [
            {
                "name": sc.character.name,
                "appearance": sc.character.appearance,
                "visual_attributes": sc.character.visual_attributes,
            }
            for sc in scene.scene_characters
            if sc.character
        ]

        scene_dict = {
            "title": scene.title,
            "description": scene.description,
            "location": scene.location,
            "time_of_day": scene.time_of_day,
            "weather": scene.weather,
            "mood": scene.mood,
            "action": scene.action,
            "camera_shot": scene.camera_shot,
            "camera_movement": scene.camera_movement.value if scene.camera_movement else None,
            "camera_angle": scene.camera_angle,
            "characters_present": [sc.character.name for sc in scene.scene_characters if sc.character],
        }

        prompt = await self._llm.build_scene_prompt(
            scene=scene_dict,
            characters=char_dicts,
            visual_style=project.visual_style if project else None,
        )

        scene.video_prompt = prompt
        scene.status = SceneStatus.PROMPT_READY
        logger.info("scene_prompt_built", scene_id=scene_id)
        return scene

    async def build_all_prompts(self, project_id: str) -> list[Scene]:
        result = await self._db.execute(
            select(Scene)
            .where(Scene.project_id == project_id)
            .options(selectinload(Scene.scene_characters).selectinload(SceneCharacter.character))
            .order_by(Scene.order)
        )
        scenes = result.scalars().all()

        updated = []
        for scene in scenes:
            if scene.status == SceneStatus.PENDING:
                await self.build_video_prompt(scene.id)
                updated.append(scene)
        return updated

    async def _load_scene_with_characters(self, scene_id: str) -> Scene:
        result = await self._db.execute(
            select(Scene)
            .where(Scene.id == scene_id)
            .options(selectinload(Scene.scene_characters).selectinload(SceneCharacter.character))
        )
        scene = result.scalar_one_or_none()
        if not scene:
            raise ValueError(f"Scene {scene_id} not found")
        return scene
