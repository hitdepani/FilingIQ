"""
Fast, deterministic API tests using FastAPI TestClient and a mocked RAG engine.
Runs in <1 second with zero API keys or model downloads (CI-ready).
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

from fastapi.testclient import TestClient

from src.api import app, query_cache, rate_limiter


@dataclass
class FakeChunk:
    chunk_id: str
    text: str
    source: str
    page: int
    score: float


class FakeRAGEngine:
    def __init__(self) -> None:
        self.docs = ["Reliance FY25", "SEBI LODR 2015"]
        self.chunks = 2735

    def total_chunks(self) -> int:
        return self.chunks

    def list_documents(self) -> list[str]:
        return list(self.docs)

    def index_pdf(self, pdf_path: Path, source_label: str) -> int:
        self.docs.append(source_label)
        self.chunks += 12
        return 12

    def search(self, query: str, top_k: int = 3, source_filter: str | None = None, mode: str = "hybrid_rerank"):
        return [
            FakeChunk(
                chunk_id="c1",
                text="Reliance Industries reported strong consolidated revenue growth across digital and retail segments.",
                source=source_filter or "Reliance FY25",
                page=14,
                score=0.94,
            )
        ]

    def generate(self, query: str, chunks: list[FakeChunk]) -> str:
        return "Reliance reported strong revenue growth in digital and retail [1]."

    def generate_stream(self, query: str, chunks: list[FakeChunk]) -> Iterator[str]:
        yield "Reliance reported "
        yield "strong revenue growth [1]."


def _client() -> TestClient:
    query_cache.clear()
    rate_limiter._hits.clear()
    app.state.engine = FakeRAGEngine()
    return TestClient(app)


def test_health_and_documents():
    with _client() as client:
        h = client.get("/health")
        assert h.status_code == 200
        assert h.json()["status"] == "ok"
        assert h.json()["chunks_indexed"] == 2735

        d = client.get("/documents")
        assert d.status_code == 200
        assert "Reliance FY25" in d.json()["documents"]


def test_query_and_cache_hit():
    with _client() as client:
        r1 = client.post("/query", json={"query": "What drove Reliance growth?"})
        assert r1.status_code == 200
        assert r1.json()["cached"] is False
        assert "[1]" in r1.json()["answer"]

        r2 = client.post("/query", json={"query": "  What   drove Reliance growth? "})
        assert r2.status_code == 200
        assert r2.json()["cached"] is True


def test_streaming_sse():
    with _client() as client:
        r = client.post("/chat/stream", json={"query": "Summarize Reliance growth"})
        assert r.status_code == 200
        assert "text/event-stream" in r.headers["content-type"]
        assert '"type": "sources"' in r.text
        assert '"type": "token"' in r.text
        assert '"type": "done"' in r.text


def test_upload_validation_and_success():
    with _client() as client:
        bad = client.post("/upload", files={"file": ("notes.txt", b"hello", "text/plain")})
        assert bad.status_code == 400

        ok = client.post("/upload", files={"file": ("sample_report.pdf", b"%PDF-1.4 fake body", "application/pdf")})
        assert ok.status_code == 200
        assert ok.json()["chunks_indexed"] == 12
        assert ok.json()["total_chunks"] == 2747
