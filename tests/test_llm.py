from __future__ import annotations

from pathlib import Path

import httpx

from rag_demo.config import Settings
from rag_demo.llm import LLMClient
from rag_demo.models import Chunk, RetrievedChunk


def _settings() -> Settings:
    return Settings(
        data_dir=Path("."),
        top_k=4,
        chunk_size=700,
        chunk_overlap=120,
        openai_api_key="test-key",
        openai_base_url="https://example.test/v1",
        openai_model="demo-model",
        llm_timeout_seconds=5,
    )


def _source() -> RetrievedChunk:
    chunk = Chunk(
        chunk_id="cloud:0",
        document_id="cloud",
        title="Cloud Governance Study Notes",
        source="02-cloud-governance.md",
        heading="Shared responsibility",
        text="The customer remains responsible for identities and data classification.",
        index=0,
    )
    return RetrievedChunk(chunk=chunk, score=1.2, rank=1)


def test_llm_client_posts_openai_compatible_payload():
    captured = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["url"] = str(request.url)
        captured["authorization"] = request.headers["Authorization"]
        captured["payload"] = request.read()
        return httpx.Response(
            200,
            json={"choices": [{"message": {"content": "Customers still own identity decisions. [1]"}}]},
        )

    transport = httpx.MockTransport(handler)
    client = LLMClient(_settings(), http_client=httpx.Client(transport=transport))
    answer = client.generate("Who is responsible for identities?", [_source()])
    assert answer.startswith("Customers still own")
    assert captured["url"] == "https://example.test/v1/chat/completions"
    assert captured["authorization"] == "Bearer test-key"
    assert b"demo-model" in captured["payload"]
    assert b"Shared responsibility" in captured["payload"]
