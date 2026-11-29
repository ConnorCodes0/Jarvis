from __future__ import annotations

from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, PydanticBaseSettingsSource, SettingsConfigDict

class PrivacySettings(BaseModel):
    mode: Literal["local_only", "hybrid", "cloud"] = "hybrid"
    store_transcripts: bool = False

class LLMSettings(BaseModel):
    provider: Literal["anthropic", "ollama"] = "anthropic"
    answer_model: str = "claude-haiku-5-5"
    timeout_s: float = Field(default=20, gt=0)

class KnowledgeSettings(BaseModel):
    root: Path | None = None

class Settings(BaseSettings):
    privacy: PrivacySettings = PrivacySettings()
    llm: LLMSettings = LLMSettings()
    knowledge: KnowledgeSettings = KnowledgeSettings()
    data_dir: Path = Path("data")
    cloud_llm_api_key: SecretStr | None = None

def deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    result = dict(base)

    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = deep_merge(result[key], value)
        
        else:
            result[key] = value
    
    return result

def load_settings(config_dir: Path = Path("config"), env_file: Path | None = Path(".env")) -> Settings:
    raise NotImplementedError