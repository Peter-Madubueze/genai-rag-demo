"""FastAPI application serving the web UI and JSON API."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

from rag_demo import __version__
from rag_demo.pipeline import RAGPipeline, get_pipeline

STATIC_DIR = Path(__file__).resolve().parent / "static"


class QueryRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=2000)
    top_k: int | None = Field(default=None, ge=1, le=10)

    @field_validator("question")
    @classmethod
    def strip_question(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 3:
            raise ValueError("Question must contain at least 3 characters")
        return cleaned


def create_app(pipeline: RAGPipeline | None = None) -> FastAPI:
    app = FastAPI(
        title="RAG Study Demo",
        description="Local retrieval-augmented generation over sample study notes.",
        version=__version__,
    )
    app.state.pipeline = pipeline

    def current_pipeline() -> RAGPipeline:
        if app.state.pipeline is None:
            app.state.pipeline = get_pipeline()
        return app.state.pipeline

    @app.get("/api/health")
    def health() -> dict[str, object]:
        rag = current_pipeline()
        return {
            "status": "ok",
            "version": __version__,
            "documents": rag.document_count,
            "chunks": rag.chunk_count,
            "llm_enabled": rag.settings.llm_enabled,
            "retriever": "bm25",
        }

    @app.post("/api/query")
    def query(payload: QueryRequest) -> dict[str, object]:
        rag = current_pipeline()
        try:
            result = rag.query(payload.question, top_k=payload.top_k)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return result.to_dict()

    @app.get("/")
    def index() -> FileResponse:
        return FileResponse(STATIC_DIR / "index.html")

    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
    return app


app = create_app()
