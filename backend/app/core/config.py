"""Application settings, read from the environment."""

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Settings from environment variables (DATABASE_URL, APP_ENV, LOG_LEVEL, ...).

    Names are matched case-insensitively. No .env file is read by the application:
    Docker Compose and the hosting environment supply the variables.
    """

    model_config = SettingsConfigDict(extra="ignore")

    database_url: str = "postgresql+psycopg://leave:leave@localhost:5432/leave"
    app_env: Literal["local", "test", "dev", "prod"] = "local"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    cors_origins: str = "http://localhost:5173"
    db_connect_timeout_seconds: int = 3
    build_sha: str = "local"

    @property
    def cors_origin_list(self) -> list[str]:
        """CORS_ORIGINS as a list; the variable is comma-separated."""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    """The process-wide settings, read once."""
    return Settings()
