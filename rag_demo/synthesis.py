"""Ground answers in retrieved passages, with extractive fallback."""

from __future__ import annotations

import logging
import re

from rag_demo.llm import LLMClient
from rag_demo.models import Citation, RetrievedChunk
from rag_demo.retrieval import tokenize

logger = logging.getLogger(__name__)

SENTENCE_RE = re.compile(r"(?<=[.!?])\s+")
NO_HIT_ANSWER = (
    "The knowledge base does not contain passages relevant to that question. "
    "Try a question about security management, cloud governance, or exam-prep study methods."
)


def split_sentences(text: str) -> list[str]:
    cleaned = re.sub(r"\s+", " ", text).strip()
    if not cleaned:
        return []
    parts = [part.strip() for part in SENTENCE_RE.split(cleaned) if part.strip()]
    return parts or [cleaned]


def citations_from_sources(sources: list[RetrievedChunk]) -> list[Citation]:
    citations: list[Citation] = []
    for source in sources:
        citations.append(
            Citation(
                marker=f"[{source.rank}]",
                title=source.chunk.title,
                source=source.chunk.source,
                heading=source.chunk.heading,
                chunk_id=source.chunk.chunk_id,
            )
        )
    return citations


def _bigrams(tokens: list[str]) -> set[tuple[str, str]]:
    return set(zip(tokens, tokens[1:]))


def _sentence_score(question: str, sentence: str, source: RetrievedChunk) -> float:
    question_tokens = tokenize(question)
    sentence_tokens = tokenize(sentence)
    if not sentence_tokens or not question_tokens:
        return 0.0
    matched = set(question_tokens) & set(sentence_tokens)
    if not matched:
        return 0.0
    phrase_hits = len(_bigrams(question_tokens) & _bigrams(sentence_tokens))
    heading_bonus = 0.5 if set(question_tokens) & set(tokenize(source.chunk.heading)) else 0.0
    rank_bonus = 1.0 / source.rank
    return (2.0 * len(matched)) + (6.0 * phrase_hits) + heading_bonus + rank_bonus


def synthesize_extractive(question: str, sources: list[RetrievedChunk], max_sentences: int = 4) -> str:
    if not sources:
        return NO_HIT_ANSWER

    ranked: list[tuple[float, int, int, str]] = []
    for source in sources:
        for sentence_index, sentence in enumerate(split_sentences(source.chunk.text)):
            score = _sentence_score(question, sentence, source)
            if score <= 0:
                continue
            ranked.append((score, source.rank, sentence_index, sentence))

    ranked.sort(key=lambda item: (-item[0], item[1], item[2]))
    selected: list[tuple[int, int, str]] = []
    seen: set[str] = set()
    for _, rank, sentence_index, sentence in ranked:
        key = sentence.lower()
        if key in seen:
            continue
        seen.add(key)
        selected.append((rank, sentence_index, sentence))
        if len(selected) >= max(1, max_sentences - 1):
            break

    if not selected:
        top = sources[0]
        selected = [(top.rank, 0, split_sentences(top.chunk.text)[0])]

    selected_keys = {(rank, index) for rank, index, _ in selected}
    source_by_rank = {source.rank: source for source in sources}
    lead_rank, lead_index, _ = selected[0]
    lead_sentences = split_sentences(source_by_rank[lead_rank].chunk.text)
    neighbor_index = lead_index + 1
    if (
        len(selected) < max_sentences
        and neighbor_index < len(lead_sentences)
        and (lead_rank, neighbor_index) not in selected_keys
    ):
        selected.append((lead_rank, neighbor_index, lead_sentences[neighbor_index]))

    selected.sort(key=lambda item: (item[0], item[1]))
    lines = [
        "Based on the retrieved knowledge-base passages:",
        "",
    ]
    for rank, _, sentence in selected:
        lines.append(f"{sentence} [{rank}]")
    return "\n".join(lines)


def synthesize_answer(
    question: str,
    sources: list[RetrievedChunk],
    llm_client: LLMClient | None = None,
) -> tuple[str, str]:
    if not sources:
        return NO_HIT_ANSWER, "none"

    if llm_client is not None:
        try:
            return llm_client.generate(question, sources), "llm"
        except Exception:
            logger.exception("LLM synthesis failed; falling back to extractive answer")

    return synthesize_extractive(question, sources), "extractive"
