# FilingIQ v2 — Production Hybrid RAG Document Assistant

FilingIQ is a fast, citation-grounded RAG (Retrieval-Augmented Generation) backend and web UI built with **Python, FastAPI, ChromaDB, BM25, Cross-Encoder Reranking, and Server-Sent Events (SSE) Streaming**.

It comes pre-configured for Indian corporate filings & SEBI regulations **and** supports **live PDF upload (`POST /upload`)** so users can index and query any PDF document on the fly.

---

## Key Upgrades in v2
- **Dynamic PDF Upload (`POST /upload`):** Upload any PDF, extract & chunk with PyMuPDF, upsert into ChromaDB, and sync the BM25 index live without restarting.
- **SSE Token Streaming (`POST /chat/stream`):** Streams tokens live from Groq or NVIDIA NIM for low Time-to-First-Token, while keeping `/query` and `/chat` backward-compatible.
- **Hybrid Search (RRF) + Cross-Encoder Reranking:** Combines BM25 lexical search + `all-MiniLM-L6-v2` dense embeddings via Reciprocal Rank Fusion (top-15), then reranks with `ms-marco-MiniLM-L-6-v2` (top-3).
- **Retrieval Benchmark (`eval/evaluate_rag.py`):** Measures `Recall@3`, `MRR@3`, and latency across BM25, Dense, Hybrid, and Hybrid+Rerank so every resume claim is backed by real data.
- **₹0-Friendly Architecture:** In-memory TTL query cache (<20ms repeat hits), per-IP rate limiting, FastAPI `lifespan` management, green `pytest` CI, and a 1-line switch between **Groq Free Tier** and **NVIDIA NIM Free API**.

---

## Run Locally on Your PC (Windows PowerShell)

1. **Keep your existing `./db/` folder** in the repo root (so all 2,735 pre-indexed chunks stay intact).
2. Create your virtual environment and install dependencies:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and add your free **Groq** or **NVIDIA NIM** API key:
   ```powershell
   copy .env.example .env
   ```
4. Start the server (serves **both** the API and the streaming UI on one port):
   ```powershell
   uvicorn src.api:app --reload --port 8000
   ```
   - Live UI: `http://localhost:8000`
   - Swagger API Docs: `http://localhost:8000/docs`

5. **Run Automated Tests & Retrieval Benchmark:**
   ```powershell
   pytest -v
   python eval/evaluate_rag.py
   ```
   *(Paste the printed Markdown table from `eval/evaluate_rag.py` right into this README and your resume!)*

---

## ₹0 Cloud Deployment Options (Zero Cost)

Because `sentence-transformers` + ChromaDB need ~1.5–2 GB RAM, 512 MB free tiers (like Render Free) will OOM. Use one of these **truly ₹0** setups instead:

### Option 1: Hugging Face Spaces (Easiest — 16 GB RAM, 2 vCPU, No Credit Card)
1. Create a new **Docker** Space on [huggingface.co/spaces](https://huggingface.co/spaces) (Free CPU Basic tier = **16 GB RAM, 2 vCPU**).
2. Push this repo (the included `Dockerfile` already listens on port `7860` and serves both the FastAPI API and `frontend/index.html` from one URL!).
3. Add `GROQ_API_KEY` (or `LLM_PROVIDER=nvidia` + `NVIDIA_API_KEY`) under **Settings → Variables and secrets**.

### Option 2: Oracle Cloud Always Free ARM VM (Best All-in-One — Up to 24 GB RAM, 4 OCPUs, ₹0 Forever)
- Spin up an **Always Free Ubuntu Ampere A1 VM** on Oracle Cloud.
- Host **both FilingIQ and PayLedger** on the same free server using Docker Compose behind Caddy/Nginx with automatic HTTPS.

### Option 3: Free LLM Inference (₹0)
- **Groq Free Tier** (`LLM_PROVIDER=groq`): Ultra-fast `llama-3.3-70b-versatile`.
- **NVIDIA NIM Free API** (`LLM_PROVIDER=nvidia`, `NVIDIA_API_KEY=...`): Free developer credits on `integrate.api.nvidia.com/v1` using `meta/llama-3.3-70b-instruct` with zero code changes.
