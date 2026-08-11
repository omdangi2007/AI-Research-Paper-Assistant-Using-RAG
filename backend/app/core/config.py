"""Typed runtime configuration loaded from environment variables."""

from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with paths resolved relative to the working directory."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "ResearchRAG"
    environment: str = "development"
    database_url: str = "sqlite:///./data/researchrag.db"
    upload_dir: Path = Path("./data/uploads")
    processed_dir: Path = Path("./data/processed")
    vector_db_path: Path = Path("./data/vectorstore")
    embedding_provider: str = "local"
    local_embedding_dimension: int = Field(default=384, ge=64, le=4096)
    mistral_embedding_dimension: int | None = Field(default=None, ge=64, le=8192)
    embedding_timeout_seconds: float = Field(default=30.0, ge=1.0, le=120.0)
    max_upload_size_mb: int = Field(default=50, ge=1, le=500)
    chunk_size: int = Field(default=1200, ge=200, le=10000)
    chunk_overlap: int = Field(default=180, ge=0, le=2000)
    top_k: int = Field(default=8, ge=1, le=50)
    rerank_top_k: int = Field(default=5, ge=1, le=20)
    hybrid_alpha: float = Field(default=0.7, ge=0.0, le=1.0)
    max_context_tokens: int = Field(default=6000, ge=500)
    chat_timeout_seconds: float = Field(default=45.0, ge=1.0, le=180.0)
    chat_max_tokens: int = Field(default=1200, ge=64, le=8000)
    conversation_history_limit: int = Field(default=6, ge=0, le=30)
    log_level: str = "INFO"
    demo_mode: bool = True
    ocr_provider: str = "none"
    mistral_api_key: str | None = None
    mistral_chat_model: str | None = None
    mistral_embedding_model: str | None = None
    mistral_ocr_model: str | None = None

    @field_validator("chunk_overlap")
    @classmethod
    def validate_overlap(cls, value: int, info: object) -> int:
        chunk_size = getattr(info, "data", {}).get("chunk_size", 1200)
        if value >= chunk_size:
            raise ValueError("CHUNK_OVERLAP must be less than CHUNK_SIZE")
        return value

    def ensure_directories(self) -> None:
        """Create locally managed data directories when the app starts."""
        for directory in (self.upload_dir, self.processed_dir, self.vector_db_path):
            directory.mkdir(parents=True, exist_ok=True)
        if self.database_url.startswith("sqlite:///"):
            Path(self.database_url.removeprefix("sqlite:///")).parent.mkdir(parents=True, exist_ok=True)


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.ensure_directories()
    return settings
