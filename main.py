"""Configuration loading without secret leakage."""
from pathlib import Path
from typing import Any
import yaml
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    database_url: str = "sqlite:///data/raw_material_assistant.db"
    default_currency: str = "EUR"
    default_language: str = "de"
    demo_mode: bool = False
    log_level: str = "INFO"
    cache_ttl_hours: int = 12

def load_yaml(path: str | Path) -> dict[str, Any]:
    with Path(path).open(encoding="utf-8") as handle:
        return yaml.safe_load(handle) or {}

def get_settings() -> Settings:
    return Settings()
