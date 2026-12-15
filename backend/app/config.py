"""Runtime configuration read from environment variables (see root .env.example)."""

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "development"
    secret_key: str = Field(default="dev-only-change-me-dev-only-change-me", min_length=32)
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60
    cors_origins: str = "http://localhost:3000"

    # Either a full SQLAlchemy URL or the POSTGRES_* parts.
    database_url: str | None = None
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str = "derma_app"
    postgres_user: str = "derma_user"
    postgres_password: str = "replace-me"

    # Uploads: 10 MB = 10,000,000 bytes (FR-02, decimal megabytes).
    max_upload_bytes: int = 10_000_000
    upload_dir: Path = Path("./uploads")
    max_image_side: int = 4096

    # Inference: "onnx" (real model) or "mock" (tests / UI development only).
    inference_backend: str = "onnx"
    model_path: Path = REPO_ROOT / "ml" / "models" / "skin_mnv3.onnx"
    model_meta_path: Path = REPO_ROOT / "ml" / "models" / "skin_mnv3.json"
    classes_config_path: Path = REPO_ROOT / "config" / "classes.json"

    # Abuse protection (requests per window per client IP).
    rate_limit_login: int = 10
    rate_limit_upload: int = 20
    rate_limit_window_seconds: int = 60

    consent_policy_version: str = "2026-12-v1"

    @property
    def sqlalchemy_url(self) -> str:
        if self.database_url:
            return self.database_url
        return (
            f"postgresql+psycopg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
