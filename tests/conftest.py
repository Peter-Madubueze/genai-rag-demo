from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from rag_demo.app import create_app
from rag_demo.config import load_settings
from rag_demo.pipeline import RAGPipeline, reset_pipeline


@pytest.fixture(autouse=True)
def _clear_pipeline_cache():
    reset_pipeline()
    yield
    reset_pipeline()


@pytest.fixture
def settings():
    return load_settings()


@pytest.fixture
def pipeline(settings):
    return RAGPipeline(settings=settings)


@pytest.fixture
def client(pipeline):
    return TestClient(create_app(pipeline=pipeline))
