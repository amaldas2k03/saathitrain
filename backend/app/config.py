from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=(".env", "../.env"), extra="ignore")

    database_url: str = "postgresql+psycopg://saathi:saathi@localhost:5433/saathi"
    jwt_secret: str = "dev-only-secret-change-me-in-production-32b"
    jwt_expire_minutes: int = 480
    cors_origins: list[str] = ["http://localhost:3000"]


settings = Settings()
