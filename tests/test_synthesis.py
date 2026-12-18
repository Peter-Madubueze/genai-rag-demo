from __future__ import annotations

from rag_demo.models import Chunk, RetrievedChunk
from rag_demo.synthesis import NO_HIT_ANSWER, synthesize_answer, synthesize_extractive


def _source() -> RetrievedChunk:
    chunk = Chunk(
        chunk_id="sec:0",
        document_id="sec",
        title="Security Management Study Notes",
        source="01-security-management.md",
        heading="Policy and accountability",
        text=(
            "Least privilege grants only the access needed for a current task. "
            "Separation of duties reduces the chance that one person can conceal a harmful action."
        ),
        index=0,
    )
    return RetrievedChunk(chunk=chunk, score=2.5, rank=1)


def test_extractive_answer_cites_retrieved_passage():
    answer = synthesize_extractive("What is least privilege?", [_source()])
    assert "Least privilege" in answer
    assert "[1]" in answer


def test_empty_sources_return_no_hit_message():
    answer, generator = synthesize_answer("unknown topic", [])
    assert answer == NO_HIT_ANSWER
    assert generator == "none"


class _FailingLLM:
    def generate(self, question, sources):
        raise RuntimeError("provider unavailable")


class _StubLLM:
    def generate(self, question, sources):
        return "Least privilege limits access to the current task. [1]"


def test_llm_answer_is_used_when_client_succeeds():
    answer, generator = synthesize_answer("What is least privilege?", [_source()], _StubLLM())
    assert generator == "llm"
    assert "[1]" in answer


def test_llm_failure_falls_back_to_extractive():
    answer, generator = synthesize_answer("What is least privilege?", [_source()], _FailingLLM())
    assert generator == "extractive"
    assert "[1]" in answer
