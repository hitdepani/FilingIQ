"""
PDF ingestion utilities: extracts page text via PyMuPDF, splits into overlapping
chunks, and upserts into ChromaDB. Works both for offline batch ingestion and
live POST /upload requests.
"""

from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Any

import fitz  # PyMuPDF

import config


def clean_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def chunk_words(text: str, chunk_size: int = config.CHUNK_SIZE, overlap: int = config.CHUNK_OVERLAP) -> list[str]:
    words = text.split()
    if not words:
        return []
    step = max(1, chunk_size - overlap)
    chunks: list[str] = []
    for start in range(0, len(words), step):
        piece = " ".join(words[start : start + chunk_size]).strip()
        if len(piece) >= 40:
            chunks.append(piece)
        if start + chunk_size >= len(words):
            break
    return chunks


def extract_pdf_chunks(pdf_path: Path, source_label: str | None = None) -> list[dict[str, Any]]:
    """Extract overlapping text chunks with page metadata from a PDF file."""
    label = source_label or pdf_path.stem
    doc = fitz.open(str(pdf_path))
    records: list[dict[str, Any]] = []

    try:
        for page_num in range(len(doc)):
            raw_text = doc[page_num].get_text("text")
            cleaned = clean_text(raw_text)
            if not cleaned:
                continue
            for idx, chunk_text in enumerate(chunk_words(cleaned)):
                digest = hashlib.md5(f"{label}:p{page_num + 1}:c{idx}:{chunk_text[:80]}".encode()).hexdigest()[:12]
                records.append(
                    {
                        "id": f"{re.sub(r'[^a-zA-Z0-9_-]', '_', label)}_p{page_num + 1}_{idx}_{digest}",
                        "text": chunk_text,
                        "metadata": {
                            "source": label,
                            "filename": pdf_path.name,
                            "page": page_num + 1,
                            "chunk_index": idx,
                        },
                    }
                )
    finally:
        doc.close()

    return records


def ingest_directory(raw_dir: Path = config.RAW_DATA_DIR) -> int:
    """Offline batch ingestion of all PDFs in data/raw/ into ChromaDB."""
    import chromadb
    from sentence_transformers import SentenceTransformer

    config.DB_DIR.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(config.DB_DIR))
    collection = client.get_or_create_collection(name=config.CHROMA_COLLECTION)
    embedder = SentenceTransformer(config.EMBEDDING_MODEL)

    pdfs = sorted(raw_dir.glob("*.pdf"))
    if not pdfs:
        print(f"No PDFs found in {raw_dir}")
        return 0

    total = 0
    for pdf in pdfs:
        records = extract_pdf_chunks(pdf)
        if not records:
            continue
        texts = [r["text"] for r in records]
        embeddings = embedder.encode(texts, show_progress_bar=False).tolist()
        collection.upsert(
            ids=[r["id"] for r in records],
            documents=texts,
            metadatas=[r["metadata"] for r in records],
            embeddings=embeddings,
        )
        total += len(records)
        print(f"Indexed {pdf.name}: {len(records)} chunks")

    print(f"Done. Total chunks indexed: {total}")
    return total


if __name__ == "__main__":
    ingest_directory()
