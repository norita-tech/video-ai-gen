from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass
class GeneratedScript:
    title: str
    synopsis: str
    scenes: list[dict[str, Any]]  # structured scene dicts
    characters: list[dict[str, Any]]
    raw_response: str


@dataclass
class GeneratedVideoJob:
    external_job_id: str
    provider: str
    status: str  # "queued" | "processing" | "complete" | "failed"
    result_url: str | None = None
    progress: float = 0.0


@dataclass
class GeneratedAudio:
    audio_url: str
    duration_seconds: float
    provider: str


class LLMProvider(ABC):
    @abstractmethod
    async def generate_script(
        self,
        premise: str,
        num_scenes: int,
        genre: str | None,
        tone: str | None,
    ) -> GeneratedScript: ...

    @abstractmethod
    async def build_scene_prompt(
        self,
        scene: dict[str, Any],
        characters: list[dict[str, Any]],
        visual_style: dict[str, Any] | None,
    ) -> str: ...

    @abstractmethod
    async def complete(self, system: str, user: str, max_tokens: int = 2048) -> str: ...


class VideoProvider(ABC):
    @abstractmethod
    async def submit_generation(
        self,
        prompt: str,
        negative_prompt: str | None,
        duration_seconds: int,
        resolution: str,
        params: dict[str, Any],
    ) -> GeneratedVideoJob: ...

    @abstractmethod
    async def poll_job(self, external_job_id: str) -> GeneratedVideoJob: ...


class TTSProvider(ABC):
    @abstractmethod
    async def synthesize(
        self,
        text: str,
        voice_profile: dict[str, Any],
    ) -> GeneratedAudio: ...
