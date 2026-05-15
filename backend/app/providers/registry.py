from app.core.config import settings
from app.providers.base import LLMProvider, VideoProvider


def get_llm_provider() -> LLMProvider:
    if settings.LLM_PROVIDER == "anthropic":
        from app.providers.llm.anthropic_provider import AnthropicLLMProvider
        return AnthropicLLMProvider()
    if settings.LLM_PROVIDER == "openai":
        from app.providers.llm.openai_provider import OpenAILLMProvider
        return OpenAILLMProvider()
    raise ValueError(f"Unknown LLM provider: {settings.LLM_PROVIDER}")


def get_video_provider() -> VideoProvider:
    if settings.VIDEO_PROVIDER == "runway":
        from app.providers.video.runway_provider import RunwayVideoProvider
        return RunwayVideoProvider()
    raise ValueError(f"Unknown video provider: {settings.VIDEO_PROVIDER}")
