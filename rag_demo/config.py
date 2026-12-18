"""Runtime configuration loaded from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent


def _env_int(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    return int(raw)


def _env_path(name: str, default: Path) -> Path:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    path = Path(raw)
    if not path.is_absolute():
        path = REPO_ROOT / path
    return path


@dataclass(frozen=True)
class Settings:
    data_dir: Path
    top_k: int
    chunk_size: int
    chunk_overlap: int
    openai_api_key: str | None
    openai_base_url: str
    openai_model: str
    llm_timeout_seconds: float

    @property
    def llm_enabled(self) -> bool:
        return bool(self.openai_api_key)


def load_settings() -> Settings:
    api_key = os.getenv("OPENAI_API_KEY", "").strip() or None
    return Settings(
        data_dir=_env_path("RAG_DATA_DIR", REPO_ROOT / "data" / "documents"),
        top_k=max(1, _env_int("RAG_TOP_K", 4)),
        chunk_size=max(200, _env_int("RAG_CHUNK_SIZE", 700)),
        chunk_overlap=max(0, _env_int("RAG_CHUNK_OVERLAP", 120)),
        openai_api_key=api_key,
        openai_base_url=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/"),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        llm_timeout_seconds=float(os.getenv("OPENAI_TIMEOUT_SECONDS", "30")),
    )
