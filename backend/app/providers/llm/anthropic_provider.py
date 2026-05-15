import json
import anthropic
from app.providers.base import LLMProvider, GeneratedScript
from app.core.config import settings
from app.core.logging import logger
from typing import Any

_SCRIPT_SYSTEM = """
You are a professional screenwriter and film director.
Generate structured, cinematic scripts optimized for AI video generation.
Always respond with valid JSON only — no prose outside the JSON block.
""".strip()

_SCRIPT_USER_TEMPLATE = """
Generate a {num_scenes}-scene cinematic script for the following premise.
Genre: {genre}
Tone: {tone}

PREMISE:
{premise}

Return JSON matching this schema exactly:
{{
  "title": "string",
  "synopsis": "string (2–3 sentences)",
  "characters": [
    {{
      "name": "string",
      "role": "protagonist|antagonist|supporting",
      "appearance": "vivid physical description for visual AI generation",
      "personality": "string",
      "voice_profile": {{"pitch": "low|mid|high", "style": "calm|energetic|raspy"}}
    }}
  ],
  "scenes": [
    {{
      "order": 0,
      "title": "string",
      "description": "string — what happens",
      "location": "string",
      "time_of_day": "dawn|morning|midday|golden_hour|dusk|night",
      "weather": "string",
      "mood": "string",
      "characters_present": ["character name"],
      "dialogue": [{{"speaker": "string", "line": "string", "emotion": "string"}}],
      "action": "physical action / blocking description",
      "camera_shot": "wide|medium|close-up|extreme_close-up|over_the_shoulder",
      "camera_movement": "static|pan_left|pan_right|dolly_in|dolly_out|tracking|handheld",
      "camera_angle": "eye-level|low-angle|high-angle|birds-eye|dutch"
    }}
  ]
}}
""".strip()


class AnthropicLLMProvider(LLMProvider):
    def __init__(self) -> None:
        self._client = anthropic.AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)

    async def complete(self, system: str, user: str, max_tokens: int = 2048) -> str:
        message = await self._client.messages.create(
            model=settings.LLM_MODEL,
            max_tokens=max_tokens,
            system=system,
            messages=[{"role": "user", "content": user}],
        )
        return message.content[0].text

    async def generate_script(
        self,
        premise: str,
        num_scenes: int,
        genre: str | None,
        tone: str | None,
    ) -> GeneratedScript:
        user_prompt = _SCRIPT_USER_TEMPLATE.format(
            num_scenes=num_scenes,
            genre=genre or "any",
            tone=tone or "cinematic",
            premise=premise,
        )
        raw = await self.complete(_SCRIPT_SYSTEM, user_prompt, max_tokens=settings.LLM_MAX_TOKENS)
        # Strip markdown code fences if present
        cleaned = raw.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.split("\n", 1)[1].rsplit("```", 1)[0]
        data = json.loads(cleaned)
        return GeneratedScript(
            title=data["title"],
            synopsis=data["synopsis"],
            scenes=data["scenes"],
            characters=data["characters"],
            raw_response=raw,
        )

    async def build_scene_prompt(
        self,
        scene: dict[str, Any],
        characters: list[dict[str, Any]],
        visual_style: dict[str, Any] | None,
    ) -> str:
        char_descriptions = "\n".join(
            f"- {c['name']}: {c.get('appearance', '')}"
            for c in characters
            if c["name"] in scene.get("characters_present", [])
        )
        style_note = ""
        if visual_style:
            style_note = f"Visual style: {json.dumps(visual_style)}"

        system = "You are a cinematographer writing precise AI video generation prompts. Be specific, vivid, and technically accurate. Respond with the prompt only — no explanation."
        user = f"""
Scene: {scene.get('title', '')}
Description: {scene.get('description', '')}
Location: {scene.get('location', '')} | Time: {scene.get('time_of_day', '')} | Weather: {scene.get('weather', '')}
Mood: {scene.get('mood', '')}
Camera: {scene.get('camera_shot', '')} shot, {scene.get('camera_movement', 'static')}, {scene.get('camera_angle', 'eye-level')} angle
Characters present:
{char_descriptions}
Action: {scene.get('action', '')}
{style_note}

Write a single, detailed video generation prompt (max 400 characters).
""".strip()
        return await self.complete(system, user, max_tokens=512)
