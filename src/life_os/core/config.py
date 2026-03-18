from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="LIFE_OS_", env_file=".env", extra="ignore")

    app_name: str = "Life OS Core"
    environment: str = "local"
    database_url: str = "sqlite:///./data/life_os.db"
    vector_index_path: str = "./data/vector_index.json"
    vector_dimensions: int = 384
    routing_rules_path: str | None = None
    max_candidate_modules: int = 3
    min_route_confidence: float = Field(default=0.55, ge=0.0, le=1.0)

    def ensure_runtime_paths(self) -> None:
        Path("data").mkdir(parents=True, exist_ok=True)


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.ensure_runtime_paths()
    return settings
