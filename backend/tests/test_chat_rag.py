from fastapi.testclient import TestClient

from app.main import app
from app.routers import chat as chat_router
from app.services import rag

client = TestClient(app)


def test_chat_uses_retrieved_context_and_returns_sources(monkeypatch):
    monkeypatch.setattr(chat_router, "retrieve_context", lambda **kwargs: {
        "context": "[1] MarketMind Research Notes",
        "sources": [{"id": "kb:research", "title": "MarketMind Research Notes", "publisher": "MarketMind research guide", "url": None, "published_at": None, "type": "knowledge_base"}],
        "warnings": [],
    })
    seen = {}
    def fake_generate(message, context):
        seen["message"] = message
        seen["context"] = context
        return "Use primary disclosures to verify the claim [1]."
    monkeypatch.setattr(chat_router, "generate_answer", fake_generate)

    response = client.post("/api/chat", json={"message": "How should I research a company?", "market": "US"})
    assert response.status_code == 200
    assert response.json()["provider_status"] == "connected"
    assert response.json()["sources"][0]["id"] == "kb:research"
    assert "[1]" in response.json()["answer"]
    assert "MarketMind Research Notes" in seen["context"]


def test_chat_rejects_empty_message():
    response = client.post("/api/chat", json={"message": ""})
    assert response.status_code == 422


def test_chat_requires_llm_configuration(monkeypatch):
    from fastapi import HTTPException
    monkeypatch.setattr(chat_router, "retrieve_context", lambda **kwargs: {"context": "", "sources": [], "warnings": []})
    monkeypatch.setattr(chat_router, "generate_answer", lambda *args: (_ for _ in ()).throw(
        HTTPException(status_code=503, detail={"code": "llm_not_configured", "message": "missing key"})
    ))
    response = client.post("/api/chat", json={"message": "What is happening in markets?"})
    assert response.status_code == 503
    assert response.json()["detail"]["code"] == "llm_not_configured"


def test_retrieval_returns_headline_metadata(monkeypatch):
    monkeypatch.setattr(rag, "fetch_news", lambda **kwargs: {
        "results": [{
            "title": "Apple reports quarterly revenue", "url": "https://example.com/apple",
            "source": "Example Publisher", "published_at": "2026-12-24T10:00:00+00:00",
        }]
    })
    result = rag.retrieve_context("Apple quarterly revenue", market="US")
    assert any(source["url"] == "https://example.com/apple" for source in result["sources"])
