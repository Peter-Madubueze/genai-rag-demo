"""Local BM25 retrieval over document chunks. No external API is required."""

from __future__ import annotations

import math
import re
from collections import Counter

from rag_demo.models import Chunk, RetrievedChunk

TOKEN_RE = re.compile(r"[a-z0-9]+")
STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "can",
    "could",
    "did",
    "do",
    "does",
    "for",
    "from",
    "how",
    "in",
    "is",
    "it",
    "of",
    "on",
    "or",
    "should",
    "that",
    "the",
    "this",
    "to",
    "what",
    "when",
    "which",
    "with",
    "would",
}


def tokenize(text: str) -> list[str]:
    return [token for token in TOKEN_RE.findall(text.lower()) if token not in STOPWORDS]


class BM25Retriever:
    """Okapi BM25 ranker over a fixed chunk collection."""

    def __init__(self, chunks: list[Chunk], k1: float = 1.5, b: float = 0.75) -> None:
        if not chunks:
            raise ValueError("Retriever requires at least one chunk")
        self.chunks = chunks
        self.k1 = k1
        self.b = b
        self._tokenized = [tokenize(self._search_text(chunk)) for chunk in chunks]
        self._heading_tokens = [tokenize(chunk.heading) for chunk in chunks]
        self._doc_len = [len(tokens) or 1 for tokens in self._tokenized]
        self._avgdl = sum(self._doc_len) / len(self._doc_len)
        self._df: Counter[str] = Counter()
        self._tf: list[Counter[str]] = []
        for tokens in self._tokenized:
            counts = Counter(tokens)
            self._tf.append(counts)
            self._df.update(counts.keys())
        self._n = len(chunks)

    @staticmethod
    def _search_text(chunk: Chunk) -> str:
        # Repeat heading tokens so section labels influence ranking.
        return f"{chunk.title} {chunk.heading} {chunk.heading} {chunk.text}"

    def _idf(self, term: str) -> float:
        df = self._df.get(term, 0)
        return math.log(1 + (self._n - df + 0.5) / (df + 0.5))

    def score(self, query: str, chunk_index: int) -> float:
        query_terms = tokenize(query)
        if not query_terms:
            return 0.0
        tf = self._tf[chunk_index]
        doc_len = self._doc_len[chunk_index]
        score = 0.0
        for term in query_terms:
            freq = tf.get(term, 0)
            if freq == 0:
                continue
            denom = freq + self.k1 * (1 - self.b + self.b * doc_len / self._avgdl)
            score += self._idf(term) * (freq * (self.k1 + 1) / denom)

        matched_terms = {term for term in query_terms if tf.get(term, 0)}
        if matched_terms:
            score += 1.5 * (len(matched_terms) / len(set(query_terms)))

        tokens = self._tokenized[chunk_index]
        body_pairs = set(zip(tokens, tokens[1:]))
        heading_pairs = set(zip(self._heading_tokens[chunk_index], self._heading_tokens[chunk_index][1:]))
        for pair in zip(query_terms, query_terms[1:]):
            if pair in heading_pairs:
                score += 6.0
            elif pair in body_pairs:
                score += 3.0
        return score

    def retrieve(self, query: str, top_k: int = 4) -> list[RetrievedChunk]:
        scored: list[tuple[float, int]] = []
        for index in range(self._n):
            value = self.score(query, index)
            if value > 0:
                scored.append((value, index))
        scored.sort(key=lambda item: (-item[0], item[1]))
        results: list[RetrievedChunk] = []
        for rank, (value, index) in enumerate(scored[: max(1, top_k)], start=1):
            results.append(RetrievedChunk(chunk=self.chunks[index], score=value, rank=rank))
        return results
