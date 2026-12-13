from typing import Literal

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=(".env", "../.env"), extra="ignore")

    database_url: str = "postgresql+psycopg://saathi:saathi@localhost:5433/saathi"
    jwt_secret: str = "dev-only-secret-change-me-in-production-32b"
    jwt_expire_minutes: int = 480
    cors_origins: list[str] = ["http://localhost:3000"]

    # LLM
    llm_provider: Literal["mock", "groq", "gemini"] = "mock"
    groq_api_key: str = ""
    groq_model: str = "openai/gpt-oss-120b"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"
    llm_timeout_s: float = 30.0

    # Abuse limits on LLM endpoints
    client_msgs_per_window: int = 30
    client_window_minutes: int = 10
    evals_per_hour: int = 10
    max_turns: int = 40
    max_message_chars: int = 1000

    @field_validator("groq_api_key", "gemini_api_key")
    @classmethod
    def _strip_key(cls, key: str) -> str:
        # Keys pasted into a dashboard often carry a trailing newline, which breaks the header.
        return key.strip()

    @field_validator("database_url")
    @classmethod
    def _use_psycopg(cls, url: str) -> str:
        url = url.strip()
        # Neon/Supabase/Render hand out postgres:// URLs; SQLAlchemy needs the driver named.
        for prefix in ("postgres://", "postgresql://"):
            if url.startswith(prefix):
                return "postgresql+psycopg://" + url[len(prefix) :]
        return url


settings = Settings()
