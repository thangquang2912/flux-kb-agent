"""Application configuration loaded from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class Config:
    """Immutable runtime configuration for flux-kb-agent."""

    api_key: str = ""
    gemini_store_name: str = "flux-kb-store"
    gemini_model: str = "gemini-2.5-flash"
    max_articles: int = 40
    docs_dir: Path = Path("docs")
    chunk_max_tokens: int = 400
    chunk_overlap_tokens: int = 60
    gcs_log_bucket: str = ""
    gcs_log_object: str = "last_run.log"

    def __post_init__(self) -> None:
        if self.max_articles < 30:
            raise ValueError(
                f"MAX_ARTICLES must be >= 30 (got {self.max_articles})."
            )
        if self.chunk_max_tokens <= 0:
            raise ValueError(
                f"CHUNK_MAX_TOKENS must be > 0 (got {self.chunk_max_tokens})."
            )
        if self.chunk_overlap_tokens < 0 or self.chunk_overlap_tokens >= self.chunk_max_tokens:
            raise ValueError(
                "CHUNK_OVERLAP_TOKENS must satisfy 0 <= overlap < CHUNK_MAX_TOKENS "
                f"(got overlap={self.chunk_overlap_tokens}, max={self.chunk_max_tokens})."
            )

    def require_api_key(self) -> str:
        """Return the configured Gemini API key or fail fast if missing."""
        if not self.api_key:
            raise ValueError("Missing Gemini API key. Set API_KEY or GEMINI_API_KEY.")
        return self.api_key


def _parse_int_env(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    try:
        return int(raw.strip())
    except ValueError as exc:
        raise ValueError(f"Environment variable {name} must be an integer (got {raw!r}).") from exc


def load_config(env_path: Path | None = None) -> Config:
    """Load configuration from `.env` (if present) and process environment."""
    load_dotenv(dotenv_path=env_path, override=False)

    api_key = (os.getenv("API_KEY") or os.getenv("GEMINI_API_KEY") or "").strip()
    gemini_store_name = (os.getenv("GEMINI_STORE_NAME") or "flux-kb-store").strip()
    gemini_model = (os.getenv("GEMINI_MODEL") or "gemini-2.5-flash").strip()
    max_articles = _parse_int_env("MAX_ARTICLES", 40)
    docs_dir = Path((os.getenv("DOCS_DIR") or "docs").strip())
    chunk_max_tokens = _parse_int_env("CHUNK_MAX_TOKENS", 400)
    chunk_overlap_tokens = _parse_int_env("CHUNK_OVERLAP_TOKENS", 60)
    gcs_log_bucket = (os.getenv("GCS_LOG_BUCKET") or "").strip()
    gcs_log_object = (os.getenv("GCS_LOG_OBJECT") or "last_run.log").strip()

    return Config(
        api_key=api_key,
        gemini_store_name=gemini_store_name,
        gemini_model=gemini_model,
        max_articles=max_articles,
        docs_dir=docs_dir,
        chunk_max_tokens=chunk_max_tokens,
        chunk_overlap_tokens=chunk_overlap_tokens,
        gcs_log_bucket=gcs_log_bucket,
        gcs_log_object=gcs_log_object,
    )
