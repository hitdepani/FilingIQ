"""
Retrieval Evaluation Benchmark for FilingIQ.
Compares BM25 vs. Dense Vector vs. Hybrid (RRF) vs. Hybrid + Cross-Encoder Reranking
on Recall@3, MRR (Mean Reciprocal Rank), and average retrieval latency.

Run locally from project root:
    python eval/evaluate_rag.py
"""

from __future__ import annotations

import time
from src.retrieve import RAGEngine

# Keyword-grounded eval set matching Reliance, TCS, Infosys filings + SEBI regulations.
# You can customize or add questions for any uploaded PDFs.
EVAL_QUESTIONS = [
    {"query": "What are SEBI LODR disclosure requirements for material events?", "expected_keywords": ["material", "disclosure", "sebi", "regulation"]},
    {"query": "What is the penalty or restriction on insider trading under SEBI PIT regulations?", "expected_keywords": ["insider", "unpublished", "price", "trading"]},
    {"query": "How did Reliance Jio or digital services perform in revenue?", "expected_keywords": ["jio", "digital", "revenue", "reliance"]},
    {"query": "What were TCS operating margins or revenue growth highlights?", "expected_keywords": ["tcs", "margin", "revenue", "operating"]},
    {"query": "What did Infosys report about AI, Topaz, or digital transformation?", "expected_keywords": ["infosys", "ai", "digital", "revenue"]},
    {"query": "What are the board independence or audit committee requirements under LODR?", "expected_keywords": ["board", "independent", "audit", "committee"]},
    {"query": "What are Reliance Retail store count or segment highlights?", "expected_keywords": ["retail", "store", "reliance"]},
    {"query": "How does TCS report employee attrition or headcount?", "expected_keywords": ["attrition", "employee", "tcs", "workforce"]},
    {"query": "What are Infosys free cash flow or dividend policy details?", "expected_keywords": ["cash", "dividend", "infosys", "capital"]},
    {"query": "What is Unpublished Price Sensitive Information (UPSI)?", "expected_keywords": ["unpublished", "price", "sensitive", "upsi"]},
]


def is_hit(chunk_text: str, keywords: list[str]) -> bool:
    lower = chunk_text.lower()
    matches = sum(1 for kw in keywords if kw in lower)
    return matches >= min(2, len(keywords))


def run_benchmark() -> None:
    print("Loading RAGEngine and indexed ChromaDB...")
    engine = RAGEngine()
    if engine.total_chunks() == 0:
        print("No chunks found in ./db/. Run `python src/ingest.py` first.")
        return

    modes = ["bm25", "dense", "hybrid", "hybrid_rerank"]
    print(f"\nEvaluating {len(EVAL_QUESTIONS)} queries across {engine.total_chunks()} indexed chunks:\n")
    print("| Retrieval Mode | Recall@3 | MRR@3 | Avg Latency (ms) |")
    print("| :--- | :---: | :---: | :---: |")

    for mode in modes:
        hits = 0
        rr_sum = 0.0
        total_ms = 0.0

        for item in EVAL_QUESTIONS:
            t0 = time.perf_counter()
            results = engine.search(item["query"], top_k=3, mode=mode)
            total_ms += (time.perf_counter() - t0) * 1000.0

            first_hit_rank = None
            for rank, chunk in enumerate(results, start=1):
                if is_hit(chunk.text, item["expected_keywords"]):
                    first_hit_rank = rank
                    break

            if first_hit_rank is not None:
                hits += 1
                rr_sum += 1.0 / first_hit_rank

        recall = (hits / len(EVAL_QUESTIONS)) * 100.0
        mrr = rr_sum / len(EVAL_QUESTIONS)
        avg_ms = total_ms / len(EVAL_QUESTIONS)
        print(f"| `{mode}` | {recall:.1f}% | {mrr:.3f} | {avg_ms:.1f} ms |")


if __name__ == "__main__":
    run_benchmark()
