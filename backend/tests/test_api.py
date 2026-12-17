"""API tests. The database and Claude are replaced with fakes,
so these tests run fast, offline and for free."""
from fastapi.testclient import TestClient

from app import main

client = TestClient(main.app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_ask_returns_answer_sources_and_latency(monkeypatch):
    fake = {
        "answer": "After 30 days [1].",
        "sources": [{"id": 1, "source": "guide.md", "chunk": 0, "text": "..."}],
        "usage": {"input_tokens": 10, "output_tokens": 5},
    }
    monkeypatch.setattr(main.rag, "answer", lambda q: dict(fake))

    res = client.post("/ask", json={"question": "When can I join on-call?"})

    assert res.status_code == 200
    body = res.json()
    assert body["answer"] == "After 30 days [1]."
    assert body["sources"][0]["source"] == "guide.md"
    assert isinstance(body["latency_ms"], int)


def test_ask_rejects_too_short_question():
    assert client.post("/ask", json={"question": "hi"}).status_code == 422


def test_ingest_rejects_unsupported_file():
    res = client.post("/ingest", files={"file": ("photo.png", b"data", "image/png")})
    assert res.status_code == 400


def test_documents_lists_files(monkeypatch):
    monkeypatch.setattr(main, "list_documents", lambda: [{"name": "guide.md", "chunks": 2}])
    assert client.get("/documents").json() == [{"name": "guide.md", "chunks": 2}]
