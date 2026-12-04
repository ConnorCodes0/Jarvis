from __future__ import annotations

from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, PydanticBaseSettingsSource, SettingsConfigDict
import yaml

class PrivacySettings(BaseModel):
    model_config: ConfigDict = ConfigDict(extra="forbid")
    mode: Literal["local_only", "hybrid", "cloud"] = "hybrid"
    store_transcripts: bool = False

class LLMSettings(BaseModel):
    model_config: ConfigDict = ConfigDict(extra="forbid")
    provider: Literal["anthropic", "ollama"] = "anthropic"
    answer_model: str = "claude-haiku-5-5"
    timeout_s: float = Field(default=20, gt=0)

class KnowledgeSettings(BaseModel):
    model_config: ConfigDict = ConfigDict(extra="forbid")
    root: Path | None = None

class Settings(BaseSettings):
    model_config: SettingsConfigDict = SettingsConfigDict(
        env_prefix="JARVIS_", 
        env_nested_delimiter="__",
        extra="forbid"
    )
    privacy: PrivacySettings = PrivacySettings()
    llm: LLMSettings = LLMSettings()
    knowledge: KnowledgeSettings = KnowledgeSettings()
    data_dir: Path = Path("data")
    cloud_llm_api_key: SecretStr | None = None

    # customise the order of settings sources so that env vars and dotenv files override config files
    @classmethod
    def settings_customise_sources(
        cls, 
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,
        dotenv_settings: PydanticBaseSettingsSource,
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        return (
            env_settings,
            dotenv_settings,
            init_settings
        )

    # validate that if the privacy mode is local_only, the llm provider must be ollama
    @model_validator(mode="after")
    def _local_only_means_local_llm(self) -> Settings:
        if self.privacy.mode == "local_only" and self.llm.provider != "ollama":
            raise ValueError("privacy.mode 'local_only' requires llm.provider 'ollama'")
        
        return self

# merge two dictionaries recursively, with the override dictionary taking precedence
def deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    result = dict(base)

    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = deep_merge(result[key], value)
        
        else:
            result[key] = value
    
    return result

# load settings from config files and environment variables, with environment variables taking precedence
def load_settings(config_dir: Path = Path("config"), env_file: Path | None = Path(".env")) -> Settings:
    merged = {}

    for filename in ["default.yaml", "local.yaml"]:
        path = config_dir / filename

        if path.exists():
            text = path.read_text(encoding="utf-8")
            data = yaml.safe_load(text) or {}

            merged = deep_merge(merged, data)

    return Settings(_env_file=env_file, **merged)