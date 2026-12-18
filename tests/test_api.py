from __future__ import annotations


def test_health_endpoint(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["documents"] >= 3
    assert payload["chunks"] >= 3
    assert payload["retriever"] == "bm25"
    assert payload["llm_enabled"] is False


def test_query_endpoint_returns_answer_and_sources(client):
    response = client.post(
        "/api/query",
        json={"question": "What does shared responsibility mean on cloud platforms such as AWS?"},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["question"].startswith("What does shared responsibility")
    assert payload["answer"]
    assert payload["generator"] == "extractive"
    assert payload["sources"]
    assert payload["citations"]
    top = payload["sources"][0]
    assert top["title"] == "Cloud Governance Study Notes"
    assert top["score"] > 0
    assert "text" in top


def test_query_endpoint_validates_short_question(client):
    response = client.post("/api/query", json={"question": "hi"})
    assert response.status_code == 422


def test_index_serves_web_ui(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "RAG Study Demo" in response.text
    css = client.get("/static/styles.css")
    js = client.get("/static/app.js")
    assert css.status_code == 200
    assert js.status_code == 200
