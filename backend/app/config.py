"""
Application configuration loaded from environment variables (.env).
Centralizing settings here keeps the rest of the codebase free of os.getenv() calls.
"""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Database
    DATABASE_URL: str = "postgresql+psycopg2://postgres:postgres@localhost:5432/aivoa"

    # Groq / LLM
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "gemma2-9b-it"

    # CORS
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    # App
    APP_ENV: str = "development"
    LOG_LEVEL: str = "INFO"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def groq_configured(self) -> bool:
        """Whether a real Groq API key is present. Used to gracefully fall back
        to deterministic stub responses when no key is configured, so the
        application remains runnable end-to-end without external credentials."""
        return bool(self.GROQ_API_KEY) and self.GROQ_API_KEY != "your_groq_api_key_here"


@lru_cache
def get_settings() -> Settings:
    return Settings()
