"""End-to-end RAG pipeline: load, chunk, retrieve, and synthesize."""

from __future__ import annotations

from rag_demo.chunker import chunk_documents
from rag_demo.config import Settings, load_settings
from rag_demo.llm import LLMClient
from rag_demo.loader import load_documents
from rag_demo.models import QueryResult
from rag_demo.retrieval import BM25Retriever
from rag_demo.synthesis import citations_from_sources, synthesize_answer


class RAGPipeline:
    def __init__(self, settings: Settings | None = None, llm_client: LLMClient | None = None) -> None:
        self.settings = settings or load_settings()
        self.documents = load_documents(self.settings.data_dir)
        self.chunks = chunk_documents(
            self.documents,
            chunk_size=self.settings.chunk_size,
            overlap=self.settings.chunk_overlap,
        )
        self.retriever = BM25Retriever(self.chunks)
        if llm_client is not None:
            self.llm_client = llm_client
        elif self.settings.llm_enabled:
            self.llm_client = LLMClient(self.settings)
        else:
            self.llm_client = None

    @property
    def document_count(self) -> int:
        return len(self.documents)

    @property
    def chunk_count(self) -> int:
        return len(self.chunks)

    def query(self, question: str, top_k: int | None = None) -> QueryResult:
        cleaned = question.strip()
        if not cleaned:
            raise ValueError("Question must not be empty")
        limit = top_k if top_k is not None else self.settings.top_k
        sources = self.retriever.retrieve(cleaned, top_k=limit)
        answer, generator = synthesize_answer(cleaned, sources, self.llm_client)
        citations = citations_from_sources(sources) if sources else []
        return QueryResult(
            question=cleaned,
            answer=answer,
            generator=generator,
            citations=citations,
            sources=sources,
        )


_PIPELINE: RAGPipeline | None = None


def get_pipeline() -> RAGPipeline:
    global _PIPELINE
    if _PIPELINE is None:
        _PIPELINE = RAGPipeline()
    return _PIPELINE


def reset_pipeline() -> None:
    global _PIPELINE
    _PIPELINE = None
