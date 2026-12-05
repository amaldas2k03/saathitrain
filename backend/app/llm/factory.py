from functools import lru_cache

import httpx

from app.config import settings
from app.llm.base import LLMClient
from app.llm.gemini import GeminiClient
from app.llm.groq import GroqClient
from app.llm.mock import MockLLMClient


def make_client(provider: str) -> LLMClient:
    http = httpx.Client(timeout=settings.llm_timeout_s)
    if provider == "groq":
        if not settings.groq_api_key:
            raise RuntimeError("GROQ_API_KEY is not set")
        return GroqClient(settings.groq_api_key, settings.groq_model, http)
    if provider == "gemini":
        if not settings.gemini_api_key:
            raise RuntimeError("GEMINI_API_KEY is not set")
        return GeminiClient(settings.gemini_api_key, settings.gemini_model, http)
    if provider == "mock":
        return MockLLMClient()
    raise RuntimeError(f"Unknown LLM_PROVIDER: {provider}")


@lru_cache
def get_llm() -> LLMClient:
    """FastAPI dependency; tests override it with a MockLLMClient."""
    return make_client(settings.llm_provider)
