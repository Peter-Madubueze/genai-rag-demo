"""Load markdown and text documents from a directory."""

from __future__ import annotations

from pathlib import Path

from rag_demo.models import Document

SUPPORTED_SUFFIXES = {".md", ".txt"}


def _title_from_text(path: Path, text: str) -> str:
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("# "):
            return stripped[2:].strip()
        if stripped:
            return stripped[:80]
    return path.stem.replace("-", " ").replace("_", " ").title()


def load_documents(data_dir: Path) -> list[Document]:
    if not data_dir.exists():
        raise FileNotFoundError(f"Document directory not found: {data_dir}")
    if not data_dir.is_dir():
        raise NotADirectoryError(f"Document path is not a directory: {data_dir}")

    documents: list[Document] = []
    for path in sorted(data_dir.iterdir()):
        if not path.is_file() or path.suffix.lower() not in SUPPORTED_SUFFIXES:
            continue
        text = path.read_text(encoding="utf-8").strip()
        if not text:
            continue
        documents.append(
            Document(
                document_id=path.stem,
                title=_title_from_text(path, text),
                source=path.name,
                text=text,
            )
        )

    if not documents:
        raise ValueError(f"No .md or .txt documents found in {data_dir}")
    return documents
