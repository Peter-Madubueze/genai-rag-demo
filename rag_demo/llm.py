"""Optional OpenAI-compatible chat completion client."""

from __future__ import annotations

import logging
from typing import Any

import httpx

from rag_demo.config import Settings
from rag_demo.models import RetrievedChunk

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a study assistant for a local knowledge base.
Answer only from the numbered source passages.
Cite sources inline with markers such as [1] or [2].
If the passages do not contain the answer, say that the knowledge base does not cover the question.
Do not invent metrics, users, exam items, or facts that are not in the sources.
Keep the answer concise and suitable for exam-prep review."""


def build_user_prompt(question: str, sources: list[RetrievedChunk]) -> str:
    blocks = []
    for source in sources:
        chunk = source.chunk
        blocks.append(
            f"[{source.rank}] {chunk.title} — {chunk.heading} ({chunk.source})\n{chunk.text}"
        )
    joined = "\n\n".join(blocks)
    return (
        f"Question: {question}\n\n"
        f"Source passages:\n{joined}\n\n"
        "Write a grounded answer with inline citations."
    )


class LLMClient:
    def __init__(self, settings: Settings, http_client: httpx.Client | None = None) -> None:
        self.settings = settings
        self._http_client = http_client

    def generate(self, question: str, sources: list[RetrievedChunk]) -> str:
        if not self.settings.llm_enabled:
            raise RuntimeError("LLM is not configured")

        payload: dict[str, Any] = {
            "model": self.settings.openai_model,
            "temperature": 0.1,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": build_user_prompt(question, sources)},
            ],
        }
        headers = {
            "Authorization": f"Bearer {self.settings.openai_api_key}",
            "Content-Type": "application/json",
        }
        url = f"{self.settings.openai_base_url}/chat/completions"

        client = self._http_client or httpx.Client(timeout=self.settings.llm_timeout_seconds)
        close_client = self._http_client is None
        try:
            response = client.post(url, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()
        finally:
            if close_client:
                client.close()

        try:
            content = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError("LLM response did not include message content") from exc
        if not isinstance(content, str) or not content.strip():
            raise RuntimeError("LLM returned an empty answer")
        return content.strip()
