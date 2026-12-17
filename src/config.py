from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "EDTE Process Trace Engine"
    app_version: str = "1.0.0"

    neo4j_uri: str = "bolt://localhost:7000"
    neo4j_user: str = "neo4j"
    neo4j_password: str = "edtepassword"
    neo4j_database: str = "neo4j"

    init_schema_on_startup: bool = True
    default_batch_size: int = 5000

    schema_path: Path = (
        Path(__file__).resolve().parent.parent
        / "schema"
        / "constraints.cypher"
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
