from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models import Project, Character, Scene, SceneCharacter, Job, JobType, JobStatus, ProjectStatus
from app.schemas.project import GenerateStoryRequest
from app.providers.registry import get_llm_provider
from app.core.logging import logger
import uuid


class StoryService:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db
        self._llm = get_llm_provider()

    async def generate_story(self, project_id: str, request: GenerateStoryRequest) -> Job:
        """
        Orchestrates full story generation:
          1. Calls LLM to produce structured script
          2. Persists characters
          3. Persists scenes with character associations
          4. Updates project with script + status
        Returns a Job record tracking the operation.
        """
        project = await self._get_project(project_id)

        job = Job(
            id=str(uuid.uuid4()),
            project_id=project_id,
            type=JobType.STORY_GENERATION,
            status=JobStatus.RUNNING,
            input_payload=request.model_dump(),
        )
        self._db.add(job)
        await self._db.flush()

        try:
            script = await self._llm.generate_script(
                premise=request.premise,
                num_scenes=request.num_scenes,
                genre=request.genre,
                tone=request.tone,
            )

            # Persist characters
            char_map: dict[str, Character] = {}
            for char_data in script.characters:
                char = Character(
                    id=str(uuid.uuid4()),
                    project_id=project_id,
                    name=char_data["name"],
                    role=char_data.get("role"),
                    appearance=char_data.get("appearance"),
                    personality=char_data.get("personality"),
                    voice_profile=char_data.get("voice_profile"),
                )
                self._db.add(char)
                char_map[char_data["name"]] = char

            await self._db.flush()

            # Persist scenes
            for scene_data in script.scenes:
                scene = Scene(
                    id=str(uuid.uuid4()),
                    project_id=project_id,
                    order=scene_data["order"],
                    title=scene_data.get("title"),
                    description=scene_data.get("description"),
                    dialogue=scene_data.get("dialogue"),
                    action=scene_data.get("action"),
                    location=scene_data.get("location"),
                    time_of_day=scene_data.get("time_of_day"),
                    weather=scene_data.get("weather"),
                    mood=scene_data.get("mood"),
                    camera_shot=scene_data.get("camera_shot"),
                    camera_angle=scene_data.get("camera_angle"),
                )
                self._db.add(scene)
                await self._db.flush()

                for char_name in scene_data.get("characters_present", []):
                    if char_name in char_map:
                        sc = SceneCharacter(
                            id=str(uuid.uuid4()),
                            scene_id=scene.id,
                            character_id=char_map[char_name].id,
                        )
                        self._db.add(sc)

            # Update project
            project.premise = request.premise
            project.script = {
                "title": script.title,
                "synopsis": script.synopsis,
                "scenes": script.scenes,
                "characters": script.characters,
            }
            project.status = ProjectStatus.READY

            job.status = JobStatus.COMPLETE
            job.output_payload = {"title": script.title, "num_scenes": len(script.scenes)}

            logger.info("story_generated", project_id=project_id, scenes=len(script.scenes))
            return job

        except Exception as exc:
            job.status = JobStatus.FAILED
            job.error_message = str(exc)
            project.status = ProjectStatus.FAILED
            logger.error("story_generation_failed", project_id=project_id, error=str(exc))
            raise

    async def _get_project(self, project_id: str) -> Project:
        result = await self._db.execute(select(Project).where(Project.id == project_id))
        project = result.scalar_one_or_none()
        if not project:
            raise ValueError(f"Project {project_id} not found")
        return project
