"""
FilingIQ FastAPI backend:
- Lifespan-managed RAG engine (no deprecated on_event)
- Blocking (/query, /chat) and SSE Streaming (/chat/stream) endpoints
- Session-isolated PDF upload & deletion (/upload, /documents)
- In-memory TTL query cache + per-IP rate limiter (0 Rs infrastructure)
"""

from __future__ import annotations

import inspect
import json
import re
import time
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field

import config


# ---- Lightweight In-Memory TTL Cache & Rate Limiter (0 Rs, no Redis needed) ----

class TTLCache:
    def __init__(self, ttl_seconds: int = config.CACHE_TTL_SECONDS, max_entries: int = 256) -> None:
        self.ttl = ttl_seconds
        self.max_entries = max_entries
        self._store: dict[str, tuple[float, Any]] = {}

    def get(self, key: str) -> Any | None:
        item = self._store.get(key)
        if not item:
            return None
        expires_at, val = item
        if time.time() > expires_at:
            self._store.pop(key, None)
            return None
        return val

    def set(self, key: str, value: Any) -> None:
        if len(self._store) >= self.max_entries:
            oldest = min(self._store, key=lambda k: self._store[k][0])
            self._store.pop(oldest, None)
        self._store[key] = (time.time() + self.ttl, value)

    def clear(self) -> None:
        self._store.clear()


class RateLimiter:
    def __init__(self, max_per_minute: int = config.RATE_LIMIT_PER_MINUTE) -> None:
        self.max_per_minute = max_per_minute
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    def check(self, client_ip: str) -> None:
        now = time.time()
        window = self._hits[client_ip]
        while window and now - window[0] > 60.0:
            window.popleft()
        if len(window) >= self.max_per_minute:
            raise HTTPException(status_code=429, detail="Rate limit exceeded. Try again in a minute.")
        window.append(now)


# ---- Pydantic Schemas ----

class QueryRequest(BaseModel):
    query: str = Field(..., min_length=2, max_length=1000)
    top_k: int = Field(default=config.TOP_K_RERANK, ge=1, le=10)
    source_filter: str | None = Field(default=None, max_length=150)


class SourceOut(BaseModel):
    source: str
    page: int
    score: float
    snippet: str


class QueryResponse(BaseModel):
    query: str
    answer: str
    sources: list[SourceOut]
    latency_ms: int
    cached: bool = False


class UploadResponse(BaseModel):
    filename: str
    source_label: str
    chunks_indexed: int
    total_chunks: int


# ---- App Lifespan ----

query_cache = TTLCache()
rate_limiter = RateLimiter()


@asynccontextmanager
async def lifespan(app: FastAPI):
    if getattr(app.state, "engine", None) is None:
        from src.retrieve import RAGEngine
        app.state.engine = RAGEngine()
    yield


app = FastAPI(
    title="FilingIQ — Hybrid RAG Document Assistant",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


def _get_engine():
    engine = getattr(app.state, "engine", None)
    if engine is None:
        raise HTTPException(status_code=503, detail="RAG engine is still initializing")
    return engine


def _get_session_id(request: Request) -> str:
    raw = (request.headers.get("X-Session-ID") or "").strip()
    clean = re.sub(r"[^a-zA-Z0-9_-]", "", raw)[:48]
    return clean or "public"


def _call_with_session(fn, *args, session_id: str, **kwargs):
    if "session_id" in inspect.signature(fn).parameters:
        kwargs["session_id"] = session_id
    return fn(*args, **kwargs)


def _cache_key(req: QueryRequest, session_id: str) -> str:
    norm = re.sub(r"\s+", " ", req.query.strip().lower())
    return f"{session_id}|{norm}|{req.top_k}|{req.source_filter or ''}"


def _format_sources(chunks: list[Any]) -> list[SourceOut]:
    return [
        SourceOut(
            source=c.source,
            page=c.page,
            score=c.score,
            snippet=c.text[:260] + ("..." if len(c.text) > 260 else ""),
        )
        for c in chunks
    ]


# ---- Routes ----

@app.get("/")
def serve_frontend():
    index_path = config.BASE_DIR / "frontend" / "index.html"
    if index_path.exists():
        return FileResponse(str(index_path))
    return {"service": "FilingIQ", "docs": "/docs"}


@app.get("/health")
def health(request: Request):
    engine = getattr(app.state, "engine", None)
    sid = _get_session_id(request)
    return {
        "status": "ok",
        "provider": config.LLM_PROVIDER,
        "model": config.LLM_MODEL,
        "chunks_indexed": _call_with_session(engine.total_chunks, session_id=sid) if engine else 0,
        "documents": len(_call_with_session(engine.list_documents, session_id=sid)) if engine else 0,
    }


@app.get("/documents")
def list_documents(request: Request):
    engine = _get_engine()
    sid = _get_session_id(request)
    docs = _call_with_session(engine.list_documents, session_id=sid)
    removable = (
        _call_with_session(engine.removable_documents, session_id=sid)
        if hasattr(engine, "removable_documents")
        else []
    )
    return {
        "documents": docs,
        "removable": removable,
        "total_chunks": _call_with_session(engine.total_chunks, session_id=sid),
    }


@app.delete("/documents/{source_label:path}")
def delete_document(request: Request, source_label: str):
    rate_limiter.check(request.client.host if request.client else "unknown")
    engine = _get_engine()
    sid = _get_session_id(request)
    try:
        removed = _call_with_session(engine.delete_document, source_label, session_id=sid)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))
    if removed == 0:
        raise HTTPException(status_code=404, detail="Document not found.")
    query_cache.clear()
    return {
        "deleted": source_label,
        "chunks_removed": removed,
        "total_chunks": _call_with_session(engine.total_chunks, session_id=sid),
    }


@app.post("/upload", response_model=UploadResponse)
async def upload_pdf(request: Request, file: UploadFile = File(...)):
    rate_limiter.check(request.client.host if request.client else "unknown")
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    raw_bytes = await file.read()
    max_bytes = config.MAX_UPLOAD_MB * 1024 * 1024
    if len(raw_bytes) > max_bytes:
        raise HTTPException(status_code=413, detail=f"File exceeds {config.MAX_UPLOAD_MB} MB limit.")
    if not raw_bytes.startswith(b"%PDF"):
        raise HTTPException(status_code=400, detail="Invalid PDF file header.")

    sid = _get_session_id(request)
    safe_name = re.sub(r"[^a-zA-Z0-9._-]", "_", Path(file.filename).name)
    config.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    saved_path = config.UPLOAD_DIR / f"{sid[:12]}_{safe_name}"
    saved_path.write_bytes(raw_bytes)

    label = Path(safe_name).stem.replace("_", " ")
    engine = _get_engine()
    try:
        chunks_added = _call_with_session(engine.index_pdf, saved_path, source_label=label, session_id=sid)
    finally:
        saved_path.unlink(missing_ok=True)

    if chunks_added == 0:
        raise HTTPException(status_code=400, detail="Could not extract readable text from this PDF.")

    query_cache.clear()
    return UploadResponse(
        filename=safe_name,
        source_label=label,
        chunks_indexed=chunks_added,
        total_chunks=_call_with_session(engine.total_chunks, session_id=sid),
    )


@app.post("/query", response_model=QueryResponse)
@app.post("/chat", response_model=QueryResponse)
def query_documents(request: Request, req: QueryRequest):
    rate_limiter.check(request.client.host if request.client else "unknown")
    start = time.perf_counter()
    sid = _get_session_id(request)

    ckey = _cache_key(req, sid)
    cached_resp = query_cache.get(ckey)
    if cached_resp is not None:
        return QueryResponse(
            **{**cached_resp, "latency_ms": max(1, int((time.perf_counter() - start) * 1000)), "cached": True}
        )

    engine = _get_engine()
    chunks = _call_with_session(
        engine.search, req.query, top_k=req.top_k, source_filter=req.source_filter, session_id=sid
    )
    try:
        answer = engine.generate(req.query, chunks)
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    latency_ms = int((time.perf_counter() - start) * 1000)
    resp = QueryResponse(
        query=req.query,
        answer=answer,
        sources=_format_sources(chunks),
        latency_ms=latency_ms,
        cached=False,
    )
    query_cache.set(ckey, resp.model_dump())
    return resp


@app.post("/chat/stream")
def stream_chat(request: Request, req: QueryRequest):
    """Server-Sent Events (SSE) streaming endpoint for low Time-to-First-Token."""
    rate_limiter.check(request.client.host if request.client else "unknown")
    start = time.perf_counter()
    sid = _get_session_id(request)
    ckey = _cache_key(req, sid)
    cached_resp = query_cache.get(ckey)

    def event_stream():
        if cached_resp is not None:
            yield f"data: {json.dumps({'type': 'sources', 'sources': cached_resp['sources'], 'cached': True})}\n\n"
            yield f"data: {json.dumps({'type': 'token', 'token': cached_resp['answer']})}\n\n"
            yield f"data: {json.dumps({'type': 'done', 'latency_ms': max(1, int((time.perf_counter() - start) * 1000)), 'cached': True})}\n\n"
            return

        engine = _get_engine()
        chunks = _call_with_session(
            engine.search, req.query, top_k=req.top_k, source_filter=req.source_filter, session_id=sid
        )
        sources = [s.model_dump() for s in _format_sources(chunks)]
        yield f"data: {json.dumps({'type': 'sources', 'sources': sources, 'cached': False})}\n\n"

        parts: list[str] = []
        try:
            for token in engine.generate_stream(req.query, chunks):
                parts.append(token)
                yield f"data: {json.dumps({'type': 'token', 'token': token})}\n\n"
        except Exception as exc:
            yield f"data: {json.dumps({'type': 'error', 'message': str(exc)})}\n\n"
            return

        latency_ms = int((time.perf_counter() - start) * 1000)
        full_answer = "".join(parts).strip()
        query_cache.set(
            ckey,
            {
                "query": req.query,
                "answer": full_answer,
                "sources": sources,
                "latency_ms": latency_ms,
                "cached": False,
            },
        )
        yield f"data: {json.dumps({'type': 'done', 'latency_ms': latency_ms, 'cached': False})}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")