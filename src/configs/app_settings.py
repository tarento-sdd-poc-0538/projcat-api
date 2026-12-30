"""Environment-backed application settings."""

from enum import StrEnum
from pathlib import Path
from typing import ClassVar, Self

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class LogFormatType(StrEnum):
    JSON = "json"
    TEXT = "text"


class AppSettings(BaseSettings):
    """Process settings. Required values have no default: a missing value fails at load."""

    model_config = SettingsConfigDict(env_prefix="APP_", extra="ignore")

    service_name: str = "projcat-api"
    environment: str = Field(min_length=1)
    log_level: str = "INFO"
    log_format: LogFormatType = LogFormatType.TEXT
    host: str = "0.0.0.0"
    port: int = 8000
    database_url: str = Field(min_length=1)
    jwt_public_key_path: Path
    # D-1 stand-in (POC): users with employed / is_admin; replaced by the real directory later.
    directory_users_path: Path

    def __init__(self) -> None:
        # Values are read from the environment only, never passed as arguments.
        super().__init__()

    _instance: ClassVar["AppSettings | None"] = None

    @classmethod
    def get_instance(cls) -> Self:
        if cls._instance is None:
            cls._instance = cls()
        assert isinstance(cls._instance, cls)
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        """Drop the cached instance (tests only)."""
        cls._instance = None
