import os
from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


def _env_str(alias: str, default: str) -> str:
    """Read legacy env alias when the canonical env name is not provided."""
    return os.getenv(alias, default)


def _env_int(alias: str, default: int) -> int:
    value = os.getenv(alias)
    if value is None or value == "":
        return default
    return int(value)


class Settings(BaseSettings):
    APP_NAME: str = "STEM Learning Resources API"
    APP_ENV: str = "development"
    API_PREFIX: str = "/api"
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    MONGO_URI: str = "mongodb://localhost:27017"
    MONGO_DB: str = "stem_learning"

    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"
    MINIO_SECURE: bool = False
    MINIO_BUCKET: str = "stem"
    MINIO_ROOT_PREFIX: str = "STEM"

    # PostgreSQL sync
    # Canonical env names for this project: POSTGRES_*
    # Also supports legacy env names from older project: PG_HOST, PG_PORT, PG_USER, PG_PASSWORD, PG_NAME.
    POSTGRES_HOST: str = Field(default_factory=lambda: _env_str("PG_HOST", "localhost"))
    POSTGRES_PORT: int = Field(default_factory=lambda: _env_int("PG_PORT", 5432))
    POSTGRES_USER: str = Field(default_factory=lambda: _env_str("PG_USER", "postgres"))
    POSTGRES_PASSWORD: str = Field(default_factory=lambda: _env_str("PG_PASSWORD", "12345678"))
    POSTGRES_DB: str = Field(default_factory=lambda: _env_str("PG_NAME", "stem_learning_pg"))
    POSTGRES_ADMIN_DB: str = "postgres"

    # Neo4j sync
    NEO4J_URI: str = "bolt://localhost:7687"
    NEO4J_USER: str = "neo4j"
    NEO4J_PASSWORD: str = "12345678"
    NEO4J_DATABASE: str = "neo4j"

    # Sync behavior
    AUTO_SYNC_ENABLED: bool = True

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @field_validator("API_PREFIX")
    @classmethod
    def normalize_api_prefix(cls, value: str) -> str:
        value = value.strip()
        if not value.startswith("/"):
            value = f"/{value}"
        return value.rstrip("/") or "/api"

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    @property
    def postgres_admin_dsn(self) -> str:
        return (
            f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_ADMIN_DB}"
        )

    @property
    def postgres_dsn(self) -> str:
        return (
            f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
