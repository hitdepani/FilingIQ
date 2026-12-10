import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
DB_DIR = BASE_DIR / "db"
RAW_DATA_DIR = BASE_DIR / "data" / "raw"
UPLOAD_DIR = BASE_DIR / "data" / "uploads"

# ---- LLM Provider (Groq Free Tier or NVIDIA NIM Free API) ----
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq").strip().lower()

if LLM_PROVIDER == "nvidia":
    LLM_API_KEY = os.getenv("NVIDIA_API_KEY", os.getenv("LLM_API_KEY", ""))
    LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://integrate.api.nvidia.com/v1")
    LLM_MODEL = os.getenv("LLM_MODEL", "meta/llama-3.3-70b-instruct")
else:
    LLM_API_KEY = os.getenv("GROQ_API_KEY", os.getenv("LLM_API_KEY", ""))
    LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1")
    LLM_MODEL = os.getenv("LLM_MODEL", "openai/gpt-oss-20b")

LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.0"))
LLM_MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "1024"))

# ---- Retrieval & Chunking ----
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
RERANKER_MODEL = os.getenv("RERANKER_MODEL", "cross-encoder/ms-marco-MiniLM-L-6-v2")
CHROMA_COLLECTION = os.getenv("CHROMA_COLLECTION", "filingiq_chunks")

CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "400"))       # words/tokens approx
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "50"))
TOP_K_RETRIEVAL = int(os.getenv("TOP_K_RETRIEVAL", "15"))
TOP_K_RERANK = int(os.getenv("TOP_K_RERANK", "3"))

# ---- Runtime Guards ----
CORS_ALLOWED_ORIGINS = [
    o.strip()
    for o in os.getenv(
        "CORS_ALLOWED_ORIGINS",
        "http://localhost:3000,http://127.0.0.1:3000,http://localhost:8000",
    ).split(",")
    if o.strip()
]
CACHE_TTL_SECONDS = int(os.getenv("CACHE_TTL_SECONDS", "600"))
RATE_LIMIT_PER_MINUTE = int(os.getenv("RATE_LIMIT_PER_MINUTE", "30"))
MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "15"))
