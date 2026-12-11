<div align="center">

<!-- Animated Banner -->
<img src="https://capsule-render.vercel.app/api?type=waving&color=0:6366f1,50:8b5cf6,100:ec4899&height=200&section=header&text=FilingIQ&fontSize=80&fontAlignY=35&animation=fadeIn&fontColor=ffffff&desc=Hybrid%20RAG%20for%20Indian%20Company%20Filings%20and%20PDFs&descAlignY=55&descSize=20&descColor=e0e7ff" width="100%"/>

<!-- Animated Typing SVG -->
<a href="https://filingiq.hitdepani.cv">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&size=19&duration=3000&pause=1000&color=818CF8&center=true&vCenter=true&multiline=true&width=760&height=110&lines=Ask+any+question+about+Indian+company+filings+%F0%9F%93%84;Upload+your+own+PDFs+with+private+session+isolation+%F0%9F%94%92;Sub-second+SSE+streaming+%2B+0.733+MRR%403+hybrid+retrieval+%E2%9A%A1" alt="Typing SVG" />
</a>

<br/>

<!-- Primary Action + CI Row -->
<p>
  <a href="https://filingiq.hitdepani.cv">
    <img src="https://img.shields.io/badge/LIVE%20DEMO-filingiq.hitdepani.cv-18181B?style=for-the-badge&logo=googlechrome&logoColor=22C55E"/>
  </a>
  <a href="https://github.com/hitdepani/FilingIQ/actions">
    <img src="https://img.shields.io/github/actions/workflow/status/hitdepani/FilingIQ/ci.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=white&label=CI%20Tests"/>
  </a>
</p>

<!-- Core Tech Stack Badges -->
<p>
  <img src="https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
  <img src="https://img.shields.io/badge/FastAPI-SSE%20Streaming-009688?style=for-the-badge&logo=fastapi&logoColor=white"/>
  <img src="https://img.shields.io/badge/ChromaDB-Hybrid%20RAG-FF6B6B?style=for-the-badge&logo=databricks&logoColor=white"/>
  <img src="https://img.shields.io/badge/Groq-openai%2Fgpt--oss--20b-F97316?style=for-the-badge&logo=lightning&logoColor=white"/>
  <img src="https://img.shields.io/badge/Docker-Oracle%20ARM64-2496ED?style=for-the-badge&logo=docker&logoColor=white"/>
</p>

<!-- Verified Metrics Badges -->
<p>
  <img src="https://img.shields.io/badge/TTFT-796ms-22C55E?style=flat-square&logo=speedtest&logoColor=white"/>
  <img src="https://img.shields.io/badge/MRR%403-0.733%20(%2B18.8%25)-8B5CF6?style=flat-square&logo=chartdotjs&logoColor=white"/>
  <img src="https://img.shields.io/badge/Chunks%20Indexed-2%2C741-6366F1?style=flat-square&logo=databricks&logoColor=white"/>
  <img src="https://img.shields.io/badge/Hosting%20Cost-%E2%82%B90%2Fmo-EC4899?style=flat-square&logo=oracle&logoColor=white"/>
  <img src="https://img.shields.io/badge/License-MIT-22C55E?style=flat-square&logo=opensourceinitiative&logoColor=white"/>
</p>

</div>

---

## 🌟 What is FilingIQ?

<div align="center">

```
╭───────────────────────────────────────────────────────────────────╮
│  📄  Ask ANY question in plain English about Indian company       │
│      filings (Reliance, TCS, Infosys, SEBI) or upload your PDFs   │
│                                                                   │
│  🔍  Two-stage Hybrid RAG: BM25 + ChromaDB Vector Search +        │
│      Reciprocal Rank Fusion (RRF) + Cross-Encoder Reranking       │
│                                                                   │
│  ⚡  Sub-second token streaming (~796 ms TTFT) with clickable     │
│      page-level citations, KaTeX math rendering & session privacy │
╰───────────────────────────────────────────────────────────────────╯
```

</div>

**FilingIQ** is a production-deployed **Hybrid Retrieval-Augmented Generation (RAG)** system live at **[filingiq.hitdepani.cv](https://filingiq.hitdepani.cv)**. Built for zero-cost cloud scale on an **Oracle Cloud Always Free ARM64 VM** behind **Caddy automatic HTTPS**, it fuses sparse BM25 keyword retrieval with dense ChromaDB vector search, reranks candidates with a cross-encoder (**0.733 MRR@3**, `+18.8%` over BM25), and streams citation-grounded answers in under a second via **Groq**.

---

## ✨ Feature Highlights

<table>
<tr>
<td width="50%">

### 🧠 Hybrid AI & Retrieval
- 🔍 **Hybrid Retrieval + RRF** — fuses BM25 lexical search with `all-MiniLM-L6-v2` dense embeddings
- 📐 **Cross-Encoder Reranking** — `ms-marco-MiniLM-L-6-v2` boosts MRR@3 to **0.733 (+18.8%)**
- ⚡ **Sub-Second SSE Streaming** — **796 ms TTFT · 930 ms total** with live latency telemetry
- 🎯 **Clickable Page Citations** — inline `[1]`, `[2]` badges with exact document, page & relevance score
- ∑ **KaTeX Math & Matrices** — renders LaTeX equations and matrices cleanly alongside Markdown

</td>
<td width="50%">

### 🔒 Multi-Tenant & Production Engineering
- 🛡️ **Per-Browser Session Isolation** — `X-Session-ID` scopes uploaded PDFs strictly to each visitor
- 🗑️ **Safe PDF Lifecycle** — instant upload indexing, temp file auto-cleanup, 1-click delete (`403` on built-in filings)
- ⚙️ **Zero-Infra Protection** — session-scoped in-memory TTL query cache + per-IP sliding-window rate limiter
- 🐳 **₹0 Production Stack** — Docker + Caddy auto-HTTPS on Oracle Cloud Mumbai ARM64 + Umami analytics
- ✅ **Automated CI & Benchmarks** — GitHub Actions `pytest` suite (`4/4` passing) + 4-way retrieval evaluator

</td>
</tr>
<tr>
<td width="50%">

### 📚 Built-in Corpus (2,741 Chunks)
- 📊 **Reliance Industries** — FY2024, FY2025, FY2026
- 💻 **TCS** — FY2024, FY2025, FY2026
- 🟢 **Infosys** — FY2024, FY2025, FY2026
- ⚖️ **SEBI Regulations** — LODR 2015 & Insider Trading 2015
- ➕ **Any User PDF** — dynamically uploaded & queried per session

</td>
<td width="50%">

### 🎨 Minimalist UI & Observability
- ✨ **Single-File Clean UI** — zero-build HTML/CSS/JS with DOMPurify XSS sanitization
- 🎛️ **Document Filtering** — query across all filings or scope down to a single PDF
- 📊 **Privacy-First Analytics** — cookieless Umami Cloud tracking (`question_asked`, `pdf_uploaded`, `pdf_removed`)
- 📖 **Interactive Swagger Docs** — live OpenAPI schema at `/docs`
- ❤️ **Health Telemetry** — `/health` reports model, chunk count, and active document count

</td>
</tr>
</table>

---

## 🏗️ System Architecture

```mermaid
flowchart LR
    subgraph Client["Browser Client (Single-File UI)"]
        UI["Minimalist HTML/JS UI\n(SSE Stream + KaTeX + DOMPurify)"]
        SID["X-Session-ID\n(localStorage Isolation)"]
    end

    subgraph Edge["Oracle Cloud Mumbai (ARM64 · ₹0/mo)"]
        Caddy["Caddy Reverse Proxy\n(Auto Let's Encrypt HTTPS\nflush_interval -1)"]
    end

    subgraph Backend["FastAPI Container (Port 7860)"]
        Guard["Per-IP Rate Limiter &\nSession-Scoped TTL Cache"]
        Routes["REST & SSE API\n(/chat/stream, /upload, /documents)"]
    end

    subgraph RAG["Two-Stage Hybrid Retrieval Engine"]
        BM25["BM25Okapi\n(Exact Tickers & Terms)"]
        Dense["ChromaDB Vector DB\n(all-MiniLM-L6-v2)"]
        RRF["Reciprocal Rank Fusion\n(k = 60)"]
        Rerank["Cross-Encoder Reranker\n(ms-marco-MiniLM-L-6-v2)"]
    end

    subgraph LLM["Groq LPU Inference"]
        Groq["openai/gpt-oss-20b\n(reasoning_effort = low)"]
    end

    UI -->|"HTTPS + X-Session-ID"| Caddy
    SID -.-> UI
    Caddy -->|"127.0.0.1:7860"| Guard
    Guard --> Routes
    Routes --> BM25
    Routes --> Dense
    BM25 --> RRF
    Dense --> RRF
    RRF --> Rerank
    Rerank -->|"Top-K Grounded Chunks"| Groq
    Groq -->|"Token-by-Token SSE + Citations"| Caddy

    style UI fill:#6366f1,color:#fff
    style Caddy fill:#0ea5e9,color:#fff
    style Rerank fill:#8b5cf6,color:#fff
    style Groq fill:#f97316,color:#fff
    style Dense fill:#3b82f6,color:#fff
```

---

## 📊 Verified Benchmarks & Performance

Evaluated with `python -m eval.evaluate_rag` across **10 domain-specific filing queries** over **2,741 indexed chunks**:

<div align="center">

| Retrieval Strategy | Recall@3 | MRR@3 | Avg Retrieval Latency | MRR@3 vs. Baseline |
|:---|:---:|:---:|:---:|:---:|
| `bm25` (Lexical Only) | 90.0% | 0.617 | 22.5 ms | Baseline |
| `dense` (Vector Only) | 80.0% | 0.683 | 42.4 ms | +10.7% |
| `hybrid` (BM25 + Dense RRF) | 90.0% | 0.617 | 69.6 ms | 0.0% |
| **`hybrid_rerank` (Production)** | **80.0%** | **0.733** | **1,288.7 ms** | **+18.8% vs. BM25 · +7.3% vs. Dense** |

</div>

### Production Latency Optimization
- **Before tuning:** `19,840 ms` end-to-end blocking latency.
- **After tuning** (`TOP_K_RETRIEVAL=8`, `reasoning_effort="low"`, SSE streaming with Caddy `flush_interval -1`): **796–994 ms TTFT** and **930–1,105 ms total response time** live on `filingiq.hitdepani.cv`.
- **Automated Test Suite (`python -m pytest -v`):** **4/4 tests passing in 2.11s** (`test_health_and_documents`, `test_query_and_cache_hit`, `test_streaming_sse`, `test_upload_validation_and_success`).

---

## 🧰 Tech Stack

<div align="center">

| Layer | Technology | Purpose |
|:---|:---|:---|
| 🌐 **API & Streaming** | <img src="https://img.shields.io/badge/FastAPI-009688?style=flat&logo=fastapi&logoColor=white"/> <img src="https://img.shields.io/badge/Uvicorn-499848?style=flat&logo=gunicorn&logoColor=white"/> | Async REST endpoints, SSE token streaming, Pydantic validation |
| 🗄️ **Vector Store** | <img src="https://img.shields.io/badge/ChromaDB-FF6B6B?style=flat&logo=databricks&logoColor=white"/> | Persistent local cosine-similarity vector store (`./db/`) |
| 🧬 **Embeddings & Rerank** | <img src="https://img.shields.io/badge/Sentence--Transformers-FFD21E?style=flat&logo=huggingface&logoColor=black"/> | `all-MiniLM-L6-v2` (384-dim) + `ms-marco-MiniLM-L-6-v2` cross-encoder |
| 🔠 **Lexical Search** | `rank-bm25` | BM25Okapi sparse retrieval fused via Reciprocal Rank Fusion |
| ⚡ **LLM Inference** | <img src="https://img.shields.io/badge/Groq-F97316?style=flat&logo=lightning&logoColor=white"/> | `openai/gpt-oss-20b` low-latency reasoning & citation synthesis |
| 📄 **PDF Pipeline** | `PyMuPDF (fitz)` | Fast block-level extraction, header/footer stripping, chunking |
| 🎨 **Frontend** | <img src="https://img.shields.io/badge/HTML5-E34F26?style=flat&logo=html5&logoColor=white"/> <img src="https://img.shields.io/badge/JavaScript-F7DF1E?style=flat&logo=javascript&logoColor=black"/> | Vanilla SPA with SSE reader, Marked, DOMPurify, KaTeX, Umami |
| ☁️ **Cloud & DevOps** | <img src="https://img.shields.io/badge/Oracle%20Cloud-F80000?style=flat&logo=oracle&logoColor=white"/> <img src="https://img.shields.io/badge/Docker-2496ED?style=flat&logo=docker&logoColor=white"/> <img src="https://img.shields.io/badge/Caddy-1F88C0?style=flat&logo=caddy&logoColor=white"/> | Always Free ARM64 VM (2 OCPU, 12 GB RAM), Auto-TLS, GitHub Actions CI |

</div>

---

## 📁 Project Structure

```text
FilingIQ/
├── .github/workflows/
│   └── ci.yml                 # Automated pytest CI on push & pull requests
├── db/                        # Persisted ChromaDB vector store (2,741 chunks)
├── eval/
│   └── evaluate_rag.py        # 4-way retrieval benchmark (Recall@3, MRR@3, latency)
├── frontend/
│   └── index.html             # Single-file UI (SSE, KaTeX, DOMPurify, session ID, Umami)
├── src/
│   ├── api.py                 # FastAPI app, SSE streaming, session isolation, cache, rate limit
│   ├── ingest.py              # Offline PDF → chunks → embeddings → ChromaDB pipeline
│   └── retrieve.py            # Hybrid BM25 + Dense + RRF + Cross-Encoder + Groq engine
├── tests/
│   └── test_api.py            # Automated tests (health, cache, SSE stream, PDF upload)
├── config.py                  # Centralized model, chunking, cache & retrieval settings
├── Dockerfile                 # Production Python 3.12-slim container (port 7860)
├── requirements.txt           # Pinned production dependencies
└── README.md
```

---

## 📡 API Reference

<details>
<summary><b>🟢 GET /health — Service status, model & chunk count</b></summary>

```json
{
  "status": "ok",
  "provider": "groq",
  "model": "openai/gpt-oss-20b",
  "chunks_indexed": 2741,
  "documents": 4
}
```
</details>

<details>
<summary><b>⚡ POST /chat/stream — Token-by-token SSE streaming with citations</b></summary>

```json
// Request Headers: X-Session-ID: <browser-uuid>
// Request Body:
{
  "query": "What was Reliance's consolidated revenue in FY2024?",
  "top_k": 3,
  "source_filter": null
}

// SSE Events:
// event: sources  -> [{"source": "Reliance FY2024", "page": 87, "score": 0.94, "snippet": "..."}]
// event: token    -> {"text": "Reliance Industries reported..."}
// event: done     -> {"ttft_ms": 796, "latency_ms": 930, "cached": false}
```
</details>

<details>
<summary><b>📤 POST /upload & DELETE /documents/{source_label} — Session-isolated PDF lifecycle</b></summary>

```json
// POST /upload (multipart/form-data, Header: X-Session-ID)
{
  "filename": "report.pdf",
  "source_label": "report",
  "chunks_indexed": 55,
  "total_chunks": 2796
}

// DELETE /documents/report (Header: X-Session-ID)
// Returns 403 Forbidden if attempting to delete a protected built-in filing
{
  "deleted": "report",
  "chunks_removed": 55,
  "total_chunks": 2741
}
```
</details>

<details>
<summary><b>🔵 POST /query (alias /chat) — Blocking JSON Q&A with TTL cache</b></summary>

```json
// Request
{ "query": "What are SEBI's insider trading disclosure requirements?" }

// Response
{
  "query": "What are SEBI's insider trading disclosure requirements?",
  "answer": "SEBI's Prohibition of Insider Trading Regulations 2015 require... [1]",
  "sources": [
    {
      "source": "SEBI Insider Trading 2015",
      "page": 3,
      "score": 0.94,
      "snippet": "Every insider shall maintain a structured digital database..."
    }
  ],
  "latency_ms": 910,
  "cached": false
}
```
</details>

---

## ⚡ Quick Start

### Option 1 — Run with Docker (Recommended)

```bash
git clone https://github.com/hitdepani/FilingIQ.git
cd FilingIQ

echo "GROQ_API_KEY=your_groq_api_key_here" > .env

docker build -t filingiq .
docker run -d --name filingiq --restart unless-stopped \
  -p 7860:7860 --env-file .env filingiq
```

Open **http://localhost:7860** — FastAPI serves both the UI and API on port `7860`.

### Option 2 — Local Development

```bash
git clone https://github.com/hitdepani/FilingIQ.git
cd FilingIQ

python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

pip install -r requirements.txt
echo "GROQ_API_KEY=your_groq_api_key_here" > .env

uvicorn src.api:app --host 0.0.0.0 --port 7860 --reload
```

### Run Tests & Retrieval Evaluation

```bash
# Run automated pytest suite
python -m pytest -v

# Run 4-way retrieval benchmark (BM25 vs. Dense vs. Hybrid vs. Hybrid + Rerank)
python -m eval.evaluate_rag
```

---

## 🗺️ Roadmap

- [x] Hybrid BM25 + ChromaDB dense retrieval with RRF
- [x] Cross-encoder reranking (`0.733 MRR@3`)
- [x] Sub-second SSE token streaming with live TTFT telemetry
- [x] Dynamic PDF upload & 1-click removal with per-browser session isolation
- [x] Document-level source filtering & KaTeX math/matrix rendering
- [x] Production HTTPS deployment on Oracle Cloud ARM64 + Caddy (`₹0/mo`)
- [x] Cookieless Umami Cloud analytics & GitHub Actions CI
- [ ] 💬 Multi-turn conversational follow-ups (session chat memory)
- [ ] 📤 Export cited answers to Markdown / PDF
- [ ] 🔄 Automated ingestion pipeline for new BSE/NSE & SEBI circulars

---

## 📜 License

This project is licensed under the **MIT License** — use it, extend it, ship it.

---

<div align="center">

<!-- Footer Wave -->
<img src="https://capsule-render.vercel.app/api?type=waving&color=0:ec4899,50:8b5cf6,100:6366f1&height=120&section=footer" width="100%"/>

**Built with ❤️ by [Hit Depani](https://github.com/hitdepani)**

[<a href="https://filingiq.hitdepani.cv"><img src="https://img.shields.io/badge/Live%20App-filingiq.hitdepani.cv-18181B?style=for-the-badge&logo=googlechrome&logoColor=22C55E"/></a>](https://filingiq.hitdepani.cv)
[<a href="https://github.com/hitdepani"><img src="https://img.shields.io/badge/GitHub-hitdepani-181717?style=for-the-badge&logo=github&logoColor=white"/></a>](https://github.com/hitdepani)
[<a href="https://www.linkedin.com/in/hit-depani-3b0698367/"><img src="https://img.shields.io/badge/LinkedIn-Hit%20Depani-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white"/></a>](https://www.linkedin.com/in/hit-depani-3b0698367/)

<br/>

*"Making financial research smarter, faster, and verifiable — one filing at a time."*

<br/>

<img src="https://visitor-badge.laobi.icu/badge?page_id=hitdepani.filingiq&left_color=6366f1&right_color=ec4899"/>
⭐ **Star this repo if FilingIQ helped you!** ⭐

</div>