"""Validated settings loaded only when explicitly requested by a caller."""

import os
import sys
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Settings for a future database integration.

    Creating this object validates inputs. Importing this module does not load
    any configuration file, so the health endpoint remains independent.
    """

    model_config = SettingsConfigDict(
        env_prefix="SUPPLYLENS_",
        env_file_encoding="utf-8",
        extra="ignore",
        hide_input_in_errors=True,
    )

    app_env: Literal["development", "test", "production"]
    db_host: str
    db_port: int = Field(ge=1, le=65535)
    db_name: str
    db_user: str
    db_password: SecretStr = Field(repr=False)

    @field_validator("db_host", "db_name", "db_user")
    @classmethod
    def require_text(cls, value: str) -> str:
        """Reject empty and whitespace-only database identifiers."""
        stripped = value.strip()
        if not stripped:
            raise ValueError("Database setting must not be empty")
        return stripped

    @field_validator("db_password")
    @classmethod
    def require_password(cls, value: SecretStr) -> SecretStr:
        """Reject blank passwords without placing their contents in errors."""
        if not value.get_secret_value().strip():
            raise ValueError("Database password must not be empty")
        return value


def load_settings() -> Settings:
    """Load a chosen dotenv file and let environment variables take priority."""
    override = os.environ.get("SUPPLYLENS_ENV_FILE")
    if override is not None:
        if not override.strip():
            raise ValueError("SUPPLYLENS_ENV_FILE must be a non-empty path")
        env_file = Path(override.strip()).expanduser()
    elif sys.platform == "win32":
        local_app_data = os.environ.get("LOCALAPPDATA")
        if not local_app_data:
            raise RuntimeError("LOCALAPPDATA is required on Windows")
        env_file = Path(local_app_data) / "SupplyLens" / "config" / ".env"
    else:
        env_file = None

    return Settings(_env_file=env_file)
