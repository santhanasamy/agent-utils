"""Settings loader with masked secrets.

Reads configuration from .env file in the current working directory (resolved
at instantiation time, not import time) and environment variables.
"""

from typing import Any

from dotenv import find_dotenv
from pydantic import SecretStr
from pydantic_settings import BaseSettings, PydanticBaseSettingsSource, SettingsConfigDict
from pydantic_settings.sources import DotEnvSettingsSource


class Settings(BaseSettings):
    """Application settings with masked secrets."""

    model_config = SettingsConfigDict(
        env_file_encoding="utf-8",
        extra="ignore",
    )

    openai_api_key: SecretStr | None = None
    tavily_api_key: SecretStr | None = None
    valyu_api_key: SecretStr | None = None
    anthropic_api_key: SecretStr | None = None
    google_api_key: SecretStr | None = None
    langsmith_api_key: SecretStr | None = None
    langsmith_tracing: bool = False
    langsmith_project: str | None = None

    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,
        dotenv_settings: PydanticBaseSettingsSource,
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        """Customize settings sources to resolve .env path at instantiation time.

        This method is called during Settings() instantiation, allowing us to
        resolve the .env path based on the current working directory at call time
        rather than at import time.
        """
        # Find .env in current working directory at instantiation time
        dotenv_path = find_dotenv(usecwd=True) or None

        # Create new dotenv settings source with runtime-resolved path
        runtime_dotenv_settings = DotEnvSettingsSource(
            settings_cls,
            env_file=dotenv_path,
            env_file_encoding="utf-8",
        )

        return (
            init_settings,
            env_settings,
            runtime_dotenv_settings,
            file_secret_settings,
        )
