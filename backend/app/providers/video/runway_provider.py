import httpx
from app.providers.base import VideoProvider, GeneratedVideoJob
from app.core.config import settings
from app.core.logging import logger
from typing import Any

RUNWAY_BASE = "https://api.dev.runwayml.com/v1"


class RunwayVideoProvider(VideoProvider):
    def __init__(self) -> None:
        self._headers = {
            "Authorization": f"Bearer {settings.RUNWAY_API_KEY}",
            "Content-Type": "application/json",
            "X-Runway-Version": "2024-11-06",
        }

    async def submit_generation(
        self,
        prompt: str,
        negative_prompt: str | None,
        duration_seconds: int,
        resolution: str,
        params: dict[str, Any],
    ) -> GeneratedVideoJob:
        payload = {
            "model": "gen3a_turbo",
            "promptText": prompt,
            "duration": duration_seconds,
            "ratio": "1280:720",
            "seed": params.get("seed"),
        }
        if negative_prompt:
            payload["promptTextNegative"] = negative_prompt

        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(
                f"{RUNWAY_BASE}/image_to_video",
                json=payload,
                headers=self._headers,
            )
            resp.raise_for_status()
            data = resp.json()

        return GeneratedVideoJob(
            external_job_id=data["id"],
            provider="runway",
            status="queued",
            progress=0.0,
        )

    async def poll_job(self, external_job_id: str) -> GeneratedVideoJob:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(
                f"{RUNWAY_BASE}/tasks/{external_job_id}",
                headers=self._headers,
            )
            resp.raise_for_status()
            data = resp.json()

        status_map = {
            "PENDING": "queued",
            "RUNNING": "processing",
            "SUCCEEDED": "complete",
            "FAILED": "failed",
            "CANCELLED": "failed",
        }
        status = status_map.get(data.get("status", "PENDING"), "queued")
        result_url = None
        if status == "complete":
            result_url = data.get("output", [None])[0]

        return GeneratedVideoJob(
            external_job_id=external_job_id,
            provider="runway",
            status=status,
            result_url=result_url,
            progress=data.get("progress", 0.0),
        )
