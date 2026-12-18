from __future__ import annotations

from rag_demo.chunker import chunk_documents
from rag_demo.loader import load_documents
from rag_demo.retrieval import BM25Retriever, tokenize


def test_tokenize_drops_stopwords():
    tokens = tokenize("How does the shared responsibility model work?")
    assert "shared" in tokens
    assert "responsibility" in tokens
    assert "the" not in tokens
    assert "how" not in tokens


def test_retrieval_ranks_cloud_notes_for_shared_responsibility(settings):
    documents = load_documents(settings.data_dir)
    chunks = chunk_documents(documents)
    retriever = BM25Retriever(chunks)
    results = retriever.retrieve("shared responsibility on cloud platforms such as AWS", top_k=3)
    assert results
    assert results[0].score > 0
    assert results[0].chunk.title == "Cloud Governance Study Notes"
    assert results[0].rank == 1


def test_retrieval_ranks_security_notes_for_least_privilege(settings):
    documents = load_documents(settings.data_dir)
    chunks = chunk_documents(documents)
    retriever = BM25Retriever(chunks)
    results = retriever.retrieve("least privilege and separation of duties", top_k=3)
    assert results
    assert results[0].chunk.title == "Security Management Study Notes"
    assert results[0].chunk.heading == "Least privilege and separation of duties"


def test_retrieval_ranks_exam_prep_notes_for_retrieval_practice(settings):
    documents = load_documents(settings.data_dir)
    chunks = chunk_documents(documents)
    retriever = BM25Retriever(chunks)
    results = retriever.retrieve("How does retrieval practice help exam preparation?", top_k=3)
    assert results
    assert results[0].chunk.title == "Exam-Prep Knowledge Base Notes"
    assert results[0].chunk.heading == "Retrieval practice and spacing"


def test_unrelated_query_returns_no_hits(settings):
    documents = load_documents(settings.data_dir)
    chunks = chunk_documents(documents)
    retriever = BM25Retriever(chunks)
    results = retriever.retrieve("xylophone quantum banana telescope", top_k=3)
    assert results == []
