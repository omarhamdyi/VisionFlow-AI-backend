"""Application configuration loaded from environment variables and `.env`."""

from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings for VisionFlow services."""

    database_url: str = "postgresql+psycopg://visionflow:visionflow@localhost:5432/visionflow"
    log_level: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
