from __future__ import annotations

from rag_demo.chunker import chunk_document, chunk_documents
from rag_demo.loader import load_documents
from rag_demo.models import Document


def test_chunk_documents_cover_sample_set(settings):
    documents = load_documents(settings.data_dir)
    chunks = chunk_documents(documents, chunk_size=settings.chunk_size, overlap=settings.chunk_overlap)
    assert chunks
    assert {chunk.document_id for chunk in chunks} == {document.document_id for document in documents}
    for chunk in chunks:
        assert chunk.text
        assert chunk.heading
        assert chunk.chunk_id.startswith(chunk.document_id)


def test_chunker_keeps_headings_and_overlap():
    document = Document(
        document_id="demo",
        title="Demo",
        source="demo.md",
        text=(
            "# Demo\n\n"
            "## First topic\n\n"
            "Alpha paragraph about access reviews and least privilege.\n\n"
            "Beta paragraph continues the access review discussion with more detail.\n\n"
            "## Second topic\n\n"
            "Gamma paragraph about incident response and recovery."
        ),
    )
    chunks = chunk_document(document, chunk_size=90, overlap=40)
    headings = [chunk.heading for chunk in chunks]
    assert "Demo" not in headings
    assert "First topic" in headings
    assert "Second topic" in headings
    first_topic_chunks = [chunk for chunk in chunks if chunk.heading == "First topic"]
    assert len(first_topic_chunks) >= 2
    assert "Beta paragraph" in first_topic_chunks[0].text or "Alpha paragraph" in first_topic_chunks[1].text
