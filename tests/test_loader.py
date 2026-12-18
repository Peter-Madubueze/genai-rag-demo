from __future__ import annotations

from pathlib import Path

import pytest

from rag_demo.loader import load_documents


def test_load_sample_documents(settings):
    documents = load_documents(settings.data_dir)
    titles = {document.title for document in documents}
    assert len(documents) >= 3
    assert "Security Management Study Notes" in titles
    assert "Cloud Governance Study Notes" in titles
    assert "Exam-Prep Knowledge Base Notes" in titles
    for document in documents:
        assert document.text
        assert document.source.endswith((".md", ".txt"))


def test_missing_directory_raises(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        load_documents(tmp_path / "missing")


def test_empty_directory_raises(tmp_path: Path):
    with pytest.raises(ValueError):
        load_documents(tmp_path)
