from __future__ import annotations

import pytest


def test_pipeline_answers_from_sample_notes(pipeline):
    result = pipeline.query("How does incident response prepare an organization?")
    assert result.sources
    assert result.generator == "extractive"
    assert result.citations
    assert "incident" in result.answer.lower() or "Incident" in result.answer
    assert result.sources[0].chunk.title == "Security Management Study Notes"


def test_pipeline_extracts_retrieval_practice_definition(pipeline):
    result = pipeline.query("How does retrieval practice help exam preparation?")
    assert "Retrieval practice asks the learner to recall" in result.answer
    assert result.sources[0].chunk.heading == "Retrieval practice and spacing"


def test_pipeline_extracts_least_privilege_definition(pipeline):
    result = pipeline.query("How does least privilege support a security management program?")
    assert "Least privilege" in result.answer
    assert result.sources[0].chunk.heading == "Least privilege and separation of duties"


def test_pipeline_rejects_blank_question(pipeline):
    with pytest.raises(ValueError):
        pipeline.query("   ")


def test_pipeline_reports_when_notes_do_not_cover_question(pipeline):
    result = pipeline.query("xylophone quantum banana telescope")
    assert result.sources == []
    assert result.generator == "none"
    assert "does not contain" in result.answer
