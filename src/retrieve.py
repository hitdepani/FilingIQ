"""
Hybrid Retrieval + Cross-Encoder Reranking + Streaming LLM Generation engine.
Supports:
- BM25 lexical search + ChromaDB dense vector search (Reciprocal Rank Fusion)
- Cross-Encoder reranking (ms-marco-MiniLM-L-6-v2)
- Dynamic PDF indexing at runtime (POST /upload)
- Both blocking and SSE streaming generation via Groq or NVIDIA NIM
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterator

import chromadb
from openai import OpenAI
from rank_bm25 import BM25Okapi
from sentence_transformers import CrossEncoder, SentenceTransformer

import config
from src.ingest import extract_pdf_chunks

SYSTEM_PROMPT = (
    "You are FilingIQ, a precise financial and document research assistant. "
    "Answer the user's question using ONLY the provided context excerpts. "
    "Cite sources inline like [1], [2]. If the context does not contain the answer, "
    "clearly state that the indexed documents do not contain that information."
)


@dataclass
class RetrievedChunk:
    chunk_id: str
    text: str
    source: str
    page: int
    score: float


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


class RAGEngine:
    def __init__(self) -> None:
        config.DB_DIR.mkdir(parents=True, exist_ok=True)
        self.embedder = SentenceTransformer(config.EMBEDDING_MODEL)
        self.reranker = CrossEncoder(config.RERANKER_MODEL)
        self.chroma_client = chromadb.PersistentClient(path=str(config.DB_DIR))

        # Auto-detect existing Chroma collection if your ./db/ uses a different name
        existing = self.chroma_client.list_collections()
        collection_name = config.CHROMA_COLLECTION
        if existing and not any(c.name == collection_name for c in existing):
            collection_name = existing[0].name
        self.collection = self.chroma_client.get_or_create_collection(name=collection_name)

        self.llm_client = OpenAI(api_key=config.LLM_API_KEY or "missing", base_url=config.LLM_BASE_URL)

        # In-memory BM25 corpus synced with ChromaDB
        self._docs: list[dict[str, Any]] = []
        self._bm25: BM25Okapi | None = None
        self.rebuild_bm25()
        self._protected_docs: set[str] = set(self.list_documents())

    def rebuild_bm25(self) -> int:
        data = self.collection.get(include=["documents", "metadatas"])
        ids = data.get("ids") or []
        docs = data.get("documents") or []
        metas = data.get("metadatas") or []

        self._docs = []
        for cid, text, meta in zip(ids, docs, metas):
            if not text:
                continue
            m = meta or {}
            src = str(m.get("source") or m.get("company") or m.get("filename") or "Document")
            page = int(m.get("page") or m.get("page_number") or 1)
            self._docs.append({"id": cid, "text": text, "source": src, "page": page})

        if self._docs:
            tokenized = [_tokenize(d["text"]) for d in self._docs]
            self._bm25 = BM25Okapi(tokenized)
        else:
            self._bm25 = None
        return len(self._docs)

    def list_documents(self) -> list[str]:
        return sorted({d["source"] for d in self._docs})

    def total_chunks(self) -> int:
        return len(self._docs)

    def index_pdf(self, pdf_path: Path, source_label: str) -> int:
        records = extract_pdf_chunks(pdf_path, source_label=source_label)
        if not records:
            return 0
        texts = [r["text"] for r in records]
        embeddings = self.embedder.encode(texts, show_progress_bar=False).tolist()
        self.collection.upsert(
            ids=[r["id"] for r in records],
            documents=texts,
            metadatas=[r["metadata"] for r in records],
            embeddings=embeddings,
        )
        self.rebuild_bm25()
        return len(records)
    def protected_documents(self) -> set[str]:
        return set(self._protected_docs)

    def delete_document(self, source_label: str) -> int:
        if source_label in self._protected_docs:
            raise PermissionError("Built-in sample documents cannot be deleted.")
        ids = [d["id"] for d in self._docs if d["source"] == source_label]
        if not ids:
            return 0
        self.collection.delete(ids=ids)
        self.rebuild_bm25()
        return len(ids)
    def search(
        self,
        query: str,
        top_k: int = config.TOP_K_RERANK,
        source_filter: str | None = None,
        mode: str = "hybrid_rerank",
    ) -> list[RetrievedChunk]:
        """
        mode: 'bm25' | 'dense' | 'hybrid' | 'hybrid_rerank'
        Supports evaluation benchmarks comparing each retrieval stage.
        """
        if not self._docs:
            return []

        bm25_ranks: dict[str, int] = {}
        dense_ranks: dict[str, int] = {}
        by_id: dict[str, dict[str, Any]] = {d["id"]: d for d in self._docs}

        # 1. BM25 Lexical Search
        if mode in ("bm25", "hybrid", "hybrid_rerank") and self._bm25 is not None:
            scores = self._bm25.get_scores(_tokenize(query))
            scored_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
            rank = 1
            for idx in scored_indices:
                doc = self._docs[idx]
                if source_filter and doc["source"] != source_filter:
                    continue
                if scores[idx] <= 0 and rank > top_k:
                    break
                bm25_ranks[doc["id"]] = rank
                rank += 1
                if rank > config.TOP_K_RETRIEVAL:
                    break

        # 2. Dense Vector Search (ChromaDB)
        if mode in ("dense", "hybrid", "hybrid_rerank"):
            q_emb = self.embedder.encode([query], show_progress_bar=False).tolist()
            n_fetch = min(config.TOP_K_RETRIEVAL * (3 if source_filter else 1), len(self._docs))
            res = self.collection.query(query_embeddings=q_emb, n_results=max(1, n_fetch))
            found_ids = (res.get("ids") or [[]])[0]
            rank = 1
            for cid in found_ids:
                doc = by_id.get(cid)
                if not doc:
                    continue
                if source_filter and doc["source"] != source_filter:
                    continue
                dense_ranks[cid] = rank
                rank += 1
                if rank > config.TOP_K_RETRIEVAL:
                    break

        # 3. Combine Candidates via Reciprocal Rank Fusion (RRF)
        candidate_ids = list(dict.fromkeys(list(bm25_ranks.keys()) + list(dense_ranks.keys())))
        if not candidate_ids:
            return []

        rrf_scores: dict[str, float] = {}
        for cid in candidate_ids:
            s = 0.0
            if cid in bm25_ranks:
                s += 1.0 / (60.0 + bm25_ranks[cid])
            if cid in dense_ranks:
                s += 1.0 / (60.0 + dense_ranks[cid])
            rrf_scores[cid] = s

        candidate_ids.sort(key=lambda cid: rrf_scores[cid], reverse=True)
        candidate_ids = candidate_ids[: config.TOP_K_RETRIEVAL]

        if mode != "hybrid_rerank":
            return [
                RetrievedChunk(
                    chunk_id=cid,
                    text=by_id[cid]["text"],
                    source=by_id[cid]["source"],
                    page=by_id[cid]["page"],
                    score=round(rrf_scores[cid], 4),
                )
                for cid in candidate_ids[:top_k]
            ]

        # 4. Cross-Encoder Reranking (truncated to 1000 chars for fast CPU scoring)
        pairs = [(query, by_id[cid]["text"][:1000]) for cid in candidate_ids]
        ce_logits = self.reranker.predict(pairs, batch_size=8)
        reranked = []
        for cid, logit in zip(candidate_ids, ce_logits):
            prob = 1.0 / (1.0 + math.exp(-float(logit)))  # sigmoid -> 0..1 confidence
            reranked.append(
                RetrievedChunk(
                    chunk_id=cid,
                    text=by_id[cid]["text"],
                    source=by_id[cid]["source"],
                    page=by_id[cid]["page"],
                    score=round(prob, 4),
                )
            )
        reranked.sort(key=lambda c: c.score, reverse=True)
        return reranked[:top_k]

    def _build_messages(self, query: str, chunks: list[RetrievedChunk]) -> list[dict[str, str]]:
        context_blocks = [
            f"[{i + 1}] Source: {c.source} (Page {c.page})\n{c.text}"
            for i, c in enumerate(chunks)
        ]
        user_msg = (
            "Context Excerpts:\n\n"
            + "\n\n---\n\n".join(context_blocks)
            + f"\n\nQuestion: {query}\nAnswer concisely with inline citations [1], [2]:"
        )
        return [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_msg},
        ]

    def _llm_extra_body(self) -> dict[str, Any] | None:
        # Keeps Groq reasoning models fast instead of burning seconds on hidden thinking tokens
        if "gpt-oss" in config.LLM_MODEL.lower():
            return {"reasoning_effort": "low"}
        return None

    def generate(self, query: str, chunks: list[RetrievedChunk]) -> str:
        if not chunks:
            return "No indexed documents matched your query. Upload a PDF or index filings first."
        if not config.LLM_API_KEY:
            raise RuntimeError(f"Missing API key for LLM_PROVIDER={config.LLM_PROVIDER}. Check your .env file.")
        kwargs: dict[str, Any] = {
            "model": config.LLM_MODEL,
            "messages": self._build_messages(query, chunks),
            "temperature": config.LLM_TEMPERATURE,
            "max_tokens": config.LLM_MAX_TOKENS,
        }
        extra = self._llm_extra_body()
        if extra:
            kwargs["extra_body"] = extra
        completion = self.llm_client.chat.completions.create(**kwargs)
        return (completion.choices[0].message.content or "").strip()

    def generate_stream(self, query: str, chunks: list[RetrievedChunk]) -> Iterator[str]:
        if not chunks:
            yield "No indexed documents matched your query. Upload a PDF or index filings first."
            return
        if not config.LLM_API_KEY:
            raise RuntimeError(f"Missing API key for LLM_PROVIDER={config.LLM_PROVIDER}. Check your .env file.")
        kwargs: dict[str, Any] = {
            "model": config.LLM_MODEL,
            "messages": self._build_messages(query, chunks),
            "temperature": config.LLM_TEMPERATURE,
            "max_tokens": config.LLM_MAX_TOKENS,
            "stream": True,
        }
        extra = self._llm_extra_body()
        if extra:
            kwargs["extra_body"] = extra
        stream = self.llm_client.chat.completions.create(**kwargs)
        for event in stream:
            delta = event.choices[0].delta.content if event.choices else None
            if delta:
                yield delta