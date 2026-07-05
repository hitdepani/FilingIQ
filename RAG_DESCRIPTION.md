# FilingIQ — Complete RAG Pipeline Documentation
### From Zero Knowledge to Full Understanding (Every Type, Every Decision Explained)

> **Who is this for?** Someone who has never heard of RAG before. After reading this, you will understand what RAG is, every major design choice (and its alternatives), why we chose what we chose, and how every line of code works — end to end.

---

## Table of Contents

1. [What is RAG? — The Big Picture](#1-what-is-rag--the-big-picture)
2. [Why RAG Instead of Just Asking an AI?](#2-why-rag-instead-of-just-asking-an-ai)
3. **[ALL TYPES OF RAG ARCHITECTURES](#3-all-types-of-rag-architectures--which-one-we-use)** ← *Which one we use & why*
4. [The Two Big Stages of RAG](#4-the-two-big-stages-of-rag)
5. [STAGE 1 — Ingestion Pipeline](#5-stage-1--ingestion-pipeline-ingestpy)
   - PDF Parsing Methods (all types, which we use)
   - Text Cleaning
   - **[ALL TYPES OF CHUNKING](#chunking-all-types-compared)** ← *6 strategies compared*
   - **[ALL TYPES OF EMBEDDINGS](#embedding-all-types-compared)** ← *Dense, Sparse, Hybrid, etc.*
   - Storing in ChromaDB
6. [STAGE 2 — Retrieval + Generation Pipeline](#6-stage-2--retrieval--generation-pipeline-retrievepy)
   - **[ALL TYPES OF RETRIEVAL METHODS](#retrieval-all-types-compared)** ← *Sparse, Dense, Hybrid, etc.*
   - **[ALL TYPES OF RERANKING](#reranking-all-types-compared)** ← *5 reranking approaches*
   - Context Formatting & Prompt Engineering
   - **[ALL LLM OPTIONS](#llm-all-options-compared)** ← *Local vs Cloud vs API*
7. **[ALL TYPES OF VECTOR DATABASES](#7-vector-databases--all-types-compared)** ← *Full comparison*
8. [The API Layer](#8-the-api-layer-apipy)
9. [Configuration](#9-configuration-configpy)
10. [Docker — Complete Explanation](#10-docker--complete-explanation)
11. [Complete Data Flow Diagram](#11-complete-data-flow-diagram)
12. [Key Code Snippets Explained](#12-key-code-snippets-explained)
13. [Common RAG Mistakes & How We Avoid Them](#13-common-rag-mistakes--how-we-avoid-them)
14. [Final Decision Summary Table](#14-final-decision-summary-table)

---

## 1. What is RAG? — The Big Picture

**RAG = Retrieval-Augmented Generation**

Imagine you have an LLM (Large Language Model) like ChatGPT. It knows a lot of general things, but it was trained on data up to a certain date, and it knows absolutely NOTHING about YOUR private documents — for example, the annual reports of Reliance, TCS, and Infosys sitting on your hard drive as PDFs.

**The fundamental problem:**
```
User: "What was Reliance's EBITDA in FY2026?"
LLM (without RAG): "I don't have access to Reliance's FY2026 report."
                    OR worse — hallucinates a wrong number confidently.
```

RAG solves this by connecting your documents to the LLM:
1. **RETRIEVE** — Find the relevant paragraph(s) from your documents
2. **AUGMENT** — Feed those paragraphs to the LLM as "context"
3. **GENERATE** — LLM reads the context and writes a precise, cited answer

```
              ┌─────────────────────────────────────────────────────┐
              │                    RAG SYSTEM                       │
              │                                                     │
  User asks:  │  1. RETRIEVE ──► Find relevant pages from PDFs    │
  "What was   │                                                     │
  Reliance    │  2. AUGMENT  ──► Give those pages to the LLM      │
  EBITDA      │                                                     │
  FY2026?"    │  3. GENERATE ──► LLM reads pages, writes answer   │
              └─────────────────────────────────────────────────────┘
```

**The key insight:** The LLM doesn't answer from memory. It reads the retrieved document sections like an open-book exam. This means answers are grounded in real documents, and you can cite exactly which page the answer came from.

---

## 2. Why RAG Instead of Just Asking an AI?

| Approach | Problem |
|---|---|
| Ask ChatGPT directly | Doesn't know your private docs. May hallucinate numbers. |
| Copy-paste PDF into ChatGPT | 300-page annual report doesn't fit in one prompt. Context window too small. |
| Fine-tune LLM on your data | Costs thousands of dollars in GPU compute. Takes days. Model still can't cite pages. |
| Upload PDF to ChatGPT | Limited file processing, proprietary data leaves your machine, usage limits. |
| Build a search engine (keyword only) | Returns full pages, not precise answers. No synthesis across multiple sources. |
| **RAG (our approach)** | ✅ Works on ANY private docs. ✅ Cites exact pages. ✅ Fast. ✅ Cheap. ✅ Always current. |

---

## 3. ALL TYPES OF RAG ARCHITECTURES — Which One We Use

Before going into implementation details, it's important to know that "RAG" is not one thing — there are several distinct RAG architectures. Each one is suited to different problems.

### Type 1: Naive RAG (Basic RAG)

```
Query → Embed → Vector Search → Top-K chunks → LLM → Answer
```

The simplest form. Embed the query, do one vector search, take top results, pass to LLM.

**Advantages:** Simple to implement, fast, cheap.
**Disadvantages:** No reranking, no query expansion, single retrieval step. Often gives mediocre results for complex questions. Retrieval quality directly limits answer quality.

**Use when:** Your documents are short, questions are simple, quick prototype.

---

### Type 2: Advanced RAG

```
Query → [Query Rewriting / Expansion] → Embed → Hybrid Search → Rerank → LLM → Answer
```

Adds pre-retrieval and post-retrieval improvements:
- **Pre-retrieval:** Query rewriting, query expansion, HyDE (Hypothetical Document Embeddings)
- **Post-retrieval:** Reranking, filtering, context compression

**Advantages:** Much better retrieval quality. Handles ambiguous queries better.
**Disadvantages:** Slower, more components to maintain, harder to debug.

**Use when:** Simple RAG gives unsatisfactory answers, questions are complex or ambiguous.

---

### Type 3: Modular RAG

The pipeline is fully modular — each step can be swapped independently:
- Swap embedding model without changing retrieval logic
- Add BM25 alongside vector search
- Plug in different rerankers
- Mix multiple retrieval strategies

**Advantages:** Maximum flexibility. A/B test individual components.
**Disadvantages:** More complex architecture.

---

### Type 4: Graph RAG

```
Documents → Knowledge Graph (entities + relationships) → Graph Traversal → Answer
```

Instead of treating documents as text chunks, builds a knowledge graph where entities (companies, people, metrics) are nodes and relationships are edges. Queries traverse the graph.

**Advantages:** Excellent for multi-hop reasoning ("Which companies that are suppliers to Reliance also export to the US?"). Great for highly structured data.
**Disadvantages:** Requires LLM to extract entities/relationships during ingestion (expensive). Complex to build and maintain.

**Use when:** Questions require connecting information across many documents through explicit relationships.

---

### Type 5: Agentic RAG

```
Query → LLM Agent → decides what tools to call
                  → may do multiple retrievals
                  → may call external APIs
                  → may do math/calculations
                  → synthesizes final answer
```

Uses an LLM as an "agent" that can call RAG retrieval as one of many tools, iterate, and decide when it has enough information.

**Advantages:** Can answer multi-step questions. Can combine retrieval with calculations.
**Disadvantages:** Expensive (many LLM calls), slow, harder to control/predict.

**Use when:** Questions require reasoning, calculation, or multi-document synthesis.

---

### Type 6: Corrective RAG (CRAG)

Adds a self-correction step: after retrieval, an LLM evaluates if the retrieved chunks are actually relevant. If not, it triggers a web search or additional retrieval before answering.

**Advantages:** Self-healing — if initial retrieval fails, it tries again.
**Disadvantages:** Very slow (extra LLM calls), complex.

---

### Type 7: Self-RAG

LLM generates special tokens during generation to decide whether to retrieve or not, and whether retrieved content is relevant. The LLM itself drives the retrieval loop.

---

### Type 8: Speculative RAG

A small "draft" model proposes an answer quickly. A larger "verifier" model checks and refines it. Faster than using the large model for full generation.

---

### ✅ Which Type We Use: Advanced RAG with Modular Design

```
Our pipeline:
Query
 │
 ▼
embed_query()           ← Pre-retrieval: query embedding
 │
 ▼
vector_search(top_k=15) ← Retrieval: vector similarity search
 │
 ▼
rerank(top_k=3)         ← Post-retrieval: CrossEncoder reranking
 │
 ▼
format_context()        ← Post-retrieval: structured context formatting
 │
 ▼
LLM(temperature=0)      ← Generation with strict source-only rules
```

**We use Advanced RAG because:**
- Naive RAG's single vector search is not precise enough for financial documents where specific numbers matter
- The two-stage retrieve-then-rerank is the industry standard for high-quality RAG
- Modular design (config.py separates all settings) lets us swap models independently
- We don't use Graph RAG or Agentic RAG because our questions are mostly factual lookups from specific documents, not multi-hop reasoning chains

**We are NOT using:**
- Graph RAG: Overkill for factual queries. Would add huge complexity for marginal gain.
- Agentic RAG: Our questions are direct lookups, not multi-step reasoning chains.
- Self-RAG / CRAG: Would require additional LLM calls per query, increasing latency and cost.

---

## 4. The Two Big Stages of RAG

```
┌──────────────────────────────────────────────────────────────────────┐
│  STAGE 1: INGESTION (Done ONCE — or when documents change)          │
│  ──────────────────────────────────────────────────────────         │
│  PDFs → Parse → Clean → Chunk → Embed → Store in ChromaDB          │
│                                                                      │
│  Analogy: Reading all books in a library, highlighting key          │
│  passages, writing index cards for each passage, filing them        │
│  in a card catalog organized by meaning (not just keywords)         │
├──────────────────────────────────────────────────────────────────────┤
│  STAGE 2: RETRIEVAL + GENERATION (Every user query)                 │
│  ─────────────────────────────────────────────────────              │
│  Query → Embed → Search → Rerank → Format → LLM → Answer           │
│                                                                      │
│  Analogy: Student asks a question → Librarian checks card           │
│  catalog → Pulls 3 most relevant index cards → Student reads        │
│  them and writes a concise answer with page citations               │
└──────────────────────────────────────────────────────────────────────┘
```

Stage 1 runs **once** (offline preparation). Stage 2 runs **every time** a user asks a question.

---

## 5. STAGE 1 — Ingestion Pipeline (`ingest.py`)

Full pipeline flow:

```
PDFs (./data/raw/)
 │
 ▼
detect_pdf_type()   → Is it text or scanned image?
 │ (text only)
 ▼
parse_pdf()         → Extract text blocks, skip headers/footers
 │
 ▼
clean_text()        → Fix encoding, normalize characters
 │
 ▼
chunk_document()    → Split into overlapping pieces
 │
 ▼
SentenceTransformer → Convert each chunk to a 384-dim vector
 │ (batches of 16)
 ▼
ChromaDB            → Save vectors + text + metadata to disk
```

---

### PDF Parsing — All Types Compared

Before chunking, we must extract raw text from the PDFs. Several approaches exist:

#### Approach 1: Simple text extraction (pdfminer, pypdf)
```python
# pypdf example
from pypdf import PdfReader
reader = PdfReader("file.pdf")
text = reader.pages[0].extract_text()
```
Gets all text on a page as one string. Fast but no layout information — headers, footers, tables all mixed together.

#### Approach 2: Block-based extraction (PyMuPDF / fitz) ← WE USE THIS
```python
import fitz
doc = fitz.open("file.pdf")
blocks = page.get_text("blocks")   # Returns (x0, y0, x1, y1, text, block_type)
```
Gets text as spatial blocks with coordinates. Lets us filter by position — headers at top, footers at bottom can be detected and skipped.

#### Approach 3: OCR-based (Tesseract, AWS Textract, Azure Form Recognizer)
For scanned PDFs (photographed paper). Runs computer vision to recognize characters in images. Very accurate but slow and expensive.

#### Approach 4: Layout-aware parsers (pdfplumber, Camelot for tables)
Specialized for extracting tables from PDFs. Preserves column alignment, merges multi-line cells. Great for financial tables.

#### Approach 5: LLM-based extraction (LlamaParse, GPT-4 Vision)
Sends PDF pages as images to an LLM which reads and transcribes the content. Handles complex layouts, mixed text+charts. Very expensive.

#### Approach 6: Unstructured.io
All-in-one library that detects document type and chooses the best extraction strategy automatically. Handles PDFs, Word docs, HTML, etc.

**Our choice: PyMuPDF (fitz) block-based extraction**

```python
# From ingest.py
doc = fitz.open(pdf_path)
for page_num in range(len(doc)):
    page = doc[page_num]
    blocks = page.get_text("blocks")
    for block in blocks:
        x0, y0, x1, y1, text, block_type = block[:6]
        if is_header_footer(y0, y1, page.rect.height):
            continue
```

**Why PyMuPDF:**
- Annual reports from Reliance, TCS, Infosys are all text PDFs (not scanned) → OCR not needed
- Block-level gives us spatial positions → can detect and skip headers/footers (which is critical — repeating "Reliance Industries Limited" on every page adds noise)
- PyMuPDF is the fastest Python PDF library — 5-10x faster than pdfminer
- Better character encoding handling than pypdf for Indian company documents (which sometimes have Unicode issues)
- Free and runs completely locally — no API costs

**Why NOT pdfminer/pypdf:** No block-level positions → can't filter headers/footers cleanly.
**Why NOT OCR:** All our documents are text PDFs, so OCR would be slow overhead for no gain.
**Why NOT table extraction (Camelot):** Financial tables need special handling; our current system treats tables as text which works for most queries. Table-aware extraction is a future enhancement.
**Why NOT LlamaParse:** Costs API credits per page. With 11 PDFs × ~200 pages = 2200 pages, this would cost significant money for each re-ingestion.

---

### Header/Footer Detection

```python
def is_header_footer(y0: float, y1: float, page_height: float) -> bool:
    margin = page_height * 0.08    # Top and bottom 8% of the page
    return y0 < margin or y1 > (page_height - margin)
```

Annual reports have repeated boilerplate at edges of every page: page numbers, "Reliance Industries Limited Annual Report FY2024", copyright notices. Filtering the top 8% and bottom 8% of each page removes ~90% of this noise without touching actual content.

---

### Text Cleaning

```python
def clean_text(text: str) -> str:
    text = re.sub(r'([A-Za-z])\s+(?=[A-Za-z])', r'\1', text)   # Fix "R e v e n u e"
    text = re.sub(r'\s+', ' ', text)                             # Collapse whitespace
    text = text.replace('"', '"').replace('"', '"')              # Smart quotes → regular
    text = text.replace('–', '-').replace('—', '-')              # Em/en dash → hyphen
    text = text.replace('\xad', '').replace('\f', '')            # Soft hyphen, form feed
    return text.strip()
```

PDFs store text as character sequences with explicit positioning. When extracted, this sometimes produces artifacts:
- `R e v e n u e` — PDF used character-by-character positioning (kerning artifacts)
- Smart quotes `"` `"` — embedding models don't handle these as well as `"`
- Soft hyphen `\xad` — invisible character used for line-wrapping hints, irrelevant once extracted
- Form feed `\f` — page break marker, meaningless in extracted text

---

## CHUNKING — ALL TYPES COMPARED

Chunking is splitting a large document into smaller pieces so they can be embedded and retrieved individually. **This is the single most impactful design decision in any RAG system.** Bad chunking → bad retrieval → bad answers, regardless of how good your other components are.

### Why Chunk at All?

```
Problem 1: Embedding models have max input size (~512 tokens)
           → Can't embed a 300-page PDF as one unit

Problem 2: Even if you could, one embedding vector for 300 pages
           would average out all the meaning → useless for search

Problem 3: LLM context window is limited
           → Can't feed the whole document as context

Solution: Break documents into small, semantically coherent pieces.
          Embed each piece. Retrieve only the most relevant pieces.
```

---

### Chunking Method 1: Fixed-Size Chunking (Character/Token Count)

```python
# Example
chunks = [text[i:i+1600] for i in range(0, len(text), 1600)]
# OR with overlap:
chunks = [text[i:i+1600] for i in range(0, len(text), 1400)]  # 200-char overlap
```

Split text into chunks of exactly N characters (or tokens). Simplest method.

**Pros:** Simple, predictable, fast, no NLP models needed.
**Cons:** Cuts mid-sentence, mid-word, mid-table. Creates semantically incomplete chunks. "Revenue was ₹15,234 cro-" (cut mid-word).

**Best for:** Quick prototypes, homogeneous text (all similar length paragraphs), when semantic coherence doesn't matter much.

---

### Chunking Method 2: Sentence-Based Chunking

```python
import nltk
sentences = nltk.sent_tokenize(text)
# Group sentences until token limit reached
chunk = []
current_tokens = 0
for sent in sentences:
    if current_tokens + len(sent)//4 > 400:
        chunks.append(' '.join(chunk))
        chunk = [sent]
        current_tokens = len(sent)//4
    else:
        chunk.append(sent)
        current_tokens += len(sent)//4
```

Split on sentence boundaries using an NLP sentence tokenizer.

**Pros:** Never cuts mid-sentence. Each chunk is grammatically complete.
**Cons:** Sentence length varies wildly. Short sentences create tiny chunks, long complex financial sentences create huge chunks. Harder to control chunk size.

**Best for:** News articles, prose documents, anywhere sentence = natural unit of meaning.

---

### Chunking Method 3: Recursive Character Text Splitting ← CLOSEST TO WHAT WE USE

```python
# LangChain implementation
from langchain.text_splitter import RecursiveCharacterTextSplitter
splitter = RecursiveCharacterTextSplitter(
    chunk_size=1600,          # target char size
    chunk_overlap=200,        # overlap
    separators=["\n\n", "\n", ". ", " ", ""]  # try these delimiters in order
)
```

Tries to split on the "best" available boundary: first tries `\n\n` (paragraph), then `\n` (line), then `. ` (sentence), then ` ` (word), then as a last resort just character position.

**Pros:** Respects natural text structure when possible. Predictable max size. Good balance of simplicity and quality.
**Cons:** Still rule-based, doesn't understand meaning.

**Our implementation is very similar to this:**
```python
# From ingest.py
for delim in ['. ', '.\n', '\n\n', '\n']:
    last_delim = text.rfind(delim, start_idx, end_idx)
    if last_delim > start_idx:
        end_idx = last_delim + len(delim)
        break
```
We try delimiters in priority order, falling back to the next if the previous doesn't exist near the target boundary.

---

### Chunking Method 4: Semantic Chunking

```python
# Split where the meaning changes significantly
from sklearn.metrics.pairwise import cosine_similarity
sentences = split_into_sentences(text)
embeddings = model.encode(sentences)
# Find "breakpoints" where consecutive sentence similarity drops sharply
breakpoints = []
for i in range(len(embeddings)-1):
    sim = cosine_similarity([embeddings[i]], [embeddings[i+1]])[0][0]
    if sim < threshold:
        breakpoints.append(i)
```

Instead of splitting at character/token positions, embeds every sentence and splits where the semantic meaning changes significantly (high drop in cosine similarity between consecutive sentences).

**Pros:** Chunks are semantically coherent. The model "understands" where topic shifts happen.
**Cons:** Very slow (must embed every sentence). Hard to control chunk size — might create tiny or massive chunks. Requires careful threshold tuning.

**Best for:** Long documents with many distinct topics, where topic boundaries are important.

---

### Chunking Method 5: Document-Structure Aware Chunking (Heading-Based)

```python
# Split at section headings like "## Revenue Analysis" or "3.1 Financial Performance"
import re
sections = re.split(r'\n#{1,3}\s+', text)
# Each section = one or more chunks
```

Uses document structure (Markdown headings, HTML tags, PDF bookmarks) to split at logical section boundaries.

**Pros:** Chunks align with author's intended structure. "Revenue Analysis" section stays together.
**Cons:** Requires structured documents. Annual reports in PDF often lose heading structure during extraction (headings look like bold text, hard to detect programmatically).

**Best for:** Markdown documentation, Word documents, HTML pages with clear heading hierarchy.

---

### Chunking Method 6: Agentic / LLM-Based Chunking

```python
# Ask an LLM to propose natural chunk boundaries
prompt = f"Split this text into coherent sections: {text}"
chunks = llm.generate(prompt)
```

An LLM reads the document and proposes where to split it based on meaning.

**Pros:** Best possible semantic quality.
**Cons:** Extremely slow, very expensive (API cost per page × thousands of pages), impractical for large corpora.

**Best for:** High-value, low-volume documents where quality >> speed.

---

### ✅ Our Chunking Choice: Recursive with Smart Boundary Detection

```python
# From ingest.py
CHUNK_SIZE    = 400   # tokens (~1600 chars)
CHUNK_OVERLAP = 50    # tokens (~200 chars)

char_size    = CHUNK_SIZE * 4      # 1600 chars
overlap_chars = CHUNK_OVERLAP * 4  # 200 chars

while start_idx < len(text):
    end_idx = min(start_idx + char_size, len(text))
    # Try to end at a natural boundary
    for delim in ['. ', '.\n', '\n\n', '\n']:
        last_delim = text.rfind(delim, start_idx, end_idx)
        if last_delim > start_idx:
            end_idx = last_delim + len(delim)
            break
    # Save chunk with metadata
    start_idx = end_idx - overlap_chars    # Overlap!
```

**Why 400 tokens (1600 chars)?**

```
Too small (50-100 tokens) examples from annual report:
  "Revenue grew by"             ← Incomplete thought
  "23% to ₹15,234 crore"       ← Missing what grew
  → Embedding of half-sentences is meaningless

Too large (800-1000 tokens) examples:
  "Revenue grew 23%... EBITDA margins... Geographic mix... 
   Subsidiary performance... ESG targets... Headcount..."
  → Many different topics mixed in one vector → averaged meaning → 
    "Revenue" query would also match "ESG targets" section

Just right (400 tokens):
  "Revenue from Operations for FY2025 grew 23% to ₹15,234 crore.
   This was driven by strong Jio Platforms performance (+31%) and
   Retail segment recovery (+18%). International revenue mix remained
   stable at 43% of total revenues."
  → One coherent financial topic → precise retrieval
```

**Why 50-token overlap (200 chars)?**

```
WITHOUT OVERLAP:
  ...EBITDA grew 23% to ₹15,000 crore driven by | strong performance in O2C...
                                        CHUNK BOUNDARY ^
  Chunk 1: "...EBITDA grew 23% to ₹15,000 crore driven by"      ← incomplete
  Chunk 2: "strong performance in O2C segment..."                 ← missing context

WITH 50-TOKEN OVERLAP:
  Chunk 1: "...EBITDA grew 23% to ₹15,000 crore driven by strong performance..."
  Chunk 2: "...driven by strong performance in O2C segment contributed to..."
  → The boundary-spanning sentence appears in BOTH chunks → no info lost
```

**Why NOT semantic chunking:** Would require embedding every sentence during ingestion — with 10,000 sentences across 11 documents, that's 10,000 extra embedding calls. Would add ~20 minutes to ingestion and still produce uncontrolled chunk sizes.

**Why NOT document-structure chunking:** Annual reports in PDF don't preserve heading structure reliably after text extraction. Headings look identical to bold body text.

**Approximate total chunks in our system:**
- 9 annual reports × avg 300 pages × avg 2.5 chunks/page = ~6,750 chunks
- 2 SEBI regulations × avg 80 pages × avg 2 chunks/page = ~320 chunks
- **Total: ~7,000–10,000 chunks in ChromaDB**

---

## EMBEDDING — ALL TYPES COMPARED

After chunking, each chunk must be converted into a vector (a list of numbers) that captures its meaning. This is "embedding."

**What is a vector?**
```
"Revenue grew by 23%" → [0.12, -0.45, 0.89, 0.02, 0.67, ...]   (384 numbers)
"Income increased 23%"→ [0.13, -0.44, 0.87, 0.03, 0.65, ...]   (384 numbers — very close!)
"The cat sat on mat"  → [0.67,  0.21, -0.34, 0.55, -0.12, ...] (384 numbers — far away)
```

Similar meaning → similar vectors → close in vector space → easy to find with search.

---

### Embedding Type 1: Sparse Embeddings (TF-IDF, BM25)

Represent text as a very high-dimensional vector (vocabulary size = 100,000+ dimensions) where most values are 0. Non-zero values are word frequency scores.

```
"Revenue grew" → [0, 0, 0, ..., 1.2 (at index "revenue"), 0, ..., 0.8 (at index "grew"), 0, ...]
Vector length = vocabulary size (~100,000)
Non-zero entries = words present in the text
```

**Pros:** Exact keyword matching. Fast. Interpretable. No training needed. Great for rare terms, proper nouns, numbers.
**Cons:** No semantic understanding. "Revenue" and "Income" are treated as completely different. Doesn't understand synonyms.

**Examples:** TF-IDF, BM25, SPLADE, uniCOIL

---

### Embedding Type 2: Dense Embeddings (Neural / Transformer-based) ← WE USE THIS

Represent text as a dense low-dimensional vector (384–1536 dimensions) where ALL values are non-zero. Produced by a neural network (transformer model) trained to put semantically similar texts close together.

```
"Revenue grew" → [0.12, -0.45, 0.89, ...]   384 numbers, all non-zero
"Income rose"  → [0.13, -0.43, 0.88, ...]   very similar! Neural net learned synonym
```

**Pros:** Semantic understanding — synonyms, paraphrases, and related concepts all get similar vectors.
**Cons:** Can miss exact keyword matches for rare terms, numbers, and specific codes (like "SEBI/LAD-NRO/GN/2015/19").

**Examples:** BERT, sentence-transformers (all-MiniLM-L6-v2), OpenAI ada-002, Cohere Embed

---

### Embedding Type 3: Hybrid Embeddings (Sparse + Dense)

Combine sparse and dense embeddings. Query is compared using BOTH methods, and results are merged.

```
Final score = α × sparse_score + (1-α) × dense_score
```

**Pros:** Best of both worlds — semantic understanding AND exact keyword precision.
**Cons:** More complex, need to tune α, need to store both types of vectors.

**Examples:** Weaviate's hybrid search, Qdrant's hybrid search, SPLADE+dense

---

### Embedding Type 4: Late Interaction Embeddings (ColBERT)

Instead of encoding the entire text as one vector, encode EACH TOKEN as its own vector. At search time, compare each query token against each document token. More complex matching.

```
"Revenue grew" → 2 vectors: [vector_for_revenue], [vector_for_grew]
"Income rose"  → 2 vectors: [vector_for_income], [vector_for_rose]
Score = max-similarity summed across query tokens
```

**Pros:** Highest retrieval accuracy. Better than standard dense embeddings.
**Cons:** Storage intensive (many vectors per chunk). Slower search (more comparisons). More complex.

**Examples:** ColBERT, ColPali (for images+text)

---

### Embedding Type 5: Multimodal Embeddings

Embed both text AND images into the same vector space. Can retrieve charts, diagrams, and text together.

**Examples:** CLIP, GPT-4V embeddings, ColPali

**Use when:** Documents contain important charts, diagrams, or image-heavy content.

---

### Embedding Type 6: Instruction-Tuned Embeddings

Embeddings that accept an "instruction" along with the text, telling the model what type of matching to do:

```python
model.encode("Represent this for financial document search: Revenue grew by 23%")
```

**Examples:** BGE with instructions, E5-Instruct, GTE-Qwen2

---

### Dense Embedding Models — Detailed Comparison

| Model | Dimensions | Size | Speed | Quality (MTEB) | Cost |
|---|---|---|---|---|---|
| **all-MiniLM-L6-v2** ← ours | 384 | 80MB | ⚡⚡⚡ Fast | Good (56.3) | Free, local |
| all-mpnet-base-v2 | 768 | 420MB | ⚡⚡ Medium | Better (63.3) | Free, local |
| bge-small-en-v1.5 | 384 | 130MB | ⚡⚡⚡ Fast | Good (62.2) | Free, local |
| bge-large-en-v1.5 | 1024 | 1.3GB | ⚡ Slow | Best local (63.5) | Free, local |
| e5-large-v2 | 1024 | 1.3GB | ⚡ Slow | Great (62.3) | Free, local |
| text-embedding-ada-002 | 1536 | API | ⚡⚡ Medium | Great (61.0) | ~$0.10/1M tokens |
| text-embedding-3-small | 1536 | API | ⚡⚡ Medium | Best (62.3) | ~$0.02/1M tokens |
| text-embedding-3-large | 3072 | API | ⚡ Slow | Excellent (64.6) | ~$0.13/1M tokens |
| Cohere Embed v3 | 1024 | API | ⚡⚡ Medium | Excellent (64.5) | ~$0.10/1M tokens |

*MTEB = Massive Text Embedding Benchmark — industry-standard retrieval quality test*

---

### ✅ Our Embedding Choice: `all-MiniLM-L6-v2` (Dense, Local)

```python
# config.py
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# ingest.py & retrieve.py
model = SentenceTransformer(EMBEDDING_MODEL)
embeddings = model.encode(texts, batch_size=8, normalize_embeddings=True)
```

**Why `all-MiniLM-L6-v2`:**

1. **Free & local:** No API calls. No cost per embedding. Works 100% offline. With ~10,000 chunks to embed, even cheap APIs ($0.02/1M tokens) would still add up. Local = infinite free embeddings.

2. **Runs on CPU:** Doesn't require a GPU. Docker container with 2GB RAM can run it comfortably.

3. **80MB size:** Fits easily in Docker image. Larger models (bge-large = 1.3GB) would significantly inflate the image size.

4. **Fast:** ~14,000 sentences/second on CPU. 10,000 chunks takes about 1-2 minutes, not 30 minutes.

5. **Quality is sufficient:** MTEB score of 56.3 sounds low, but for financial English text (which is well-structured, explicit, and uses standard vocabulary), it performs much better than average. The gap between 56 and 64 MTEB mostly shows up on conversational or ambiguous text, not on formal financial documents.

6. **`normalize_embeddings=True`:** Makes all vectors unit-length (length = 1). This means:
   - Similarity = dot product (faster than full cosine formula)
   - Score range is -1 to +1 (easier to interpret)
   - Long documents don't produce "louder" vectors that dominate results

**Why NOT OpenAI ada-002:** Our documents are private financial data. Sending them to OpenAI's API means they leave our server. Also, 10,000 chunks × 400 tokens = 4M tokens × $0.10/1M = $0.40 for initial ingestion (affordable), but every re-ingestion (adding new PDFs) costs money.

**Why NOT bge-large-en-v1.5:** 1.3GB model vs 80MB. In our Docker container with 2-4GB RAM total (2GB for ChromaDB + models + API overhead), a 1.3GB embedding model alone would cause memory pressure and potential OOM crashes.

**Where we COULD upgrade:** If we wanted better retrieval quality and had more RAM, `bge-small-en-v1.5` (130MB, better MTEB) or `bge-base-en-v1.5` (400MB) would be the next step up.

---

## 6. STAGE 2 — Retrieval + Generation Pipeline (`retrieve.py`)

```
User Question
 │
 ▼
embed_query()        ← Convert question to same vector space as chunks
 │
 ▼
vector_search(k=15)  ← ChromaDB: find 15 most similar chunks
 │
 ▼
rerank(k=3)          ← CrossEncoder: score all 15 pairs, keep top 3
 │
 ▼
format_context()     ← Build structured SOURCE BLOCKS string
 │
 ▼
Groq LLM             ← Generate answer using ONLY the source blocks
 │
 ▼
Answer + Citations
```

---

## RETRIEVAL — ALL TYPES COMPARED

Retrieval is the process of finding relevant document chunks given a user query. Several fundamentally different approaches exist.

### Retrieval Type 1: Sparse Retrieval (BM25 / TF-IDF)

```python
from rank_bm25 import BM25Okapi
tokenized_corpus = [doc.split() for doc in all_chunks]
bm25 = BM25Okapi(tokenized_corpus)
scores = bm25.get_scores(query.split())
top_k_indices = np.argsort(scores)[-15:]
```

Classic keyword search. Scores each document by term frequency (how often query words appear) and inverse document frequency (how rare those words are overall).

**Pros:** Exact keyword matching. Finds "SEBI/LAD-NRO/GN/2015/19" perfectly. Fast. No ML models needed. Works well with numbers, codes, proper nouns.
**Cons:** "Revenue" and "Income" score as completely different. Fails on paraphrase/synonym queries.

**BM25 formula:**
```
Score(D, Q) = Σ IDF(qi) × f(qi, D) × (k1 + 1) / (f(qi, D) + k1 × (1 - b + b × |D|/avgdl))
Where: IDF = inverse document frequency, f = term frequency, b/k1 = tuning params
```

---

### Retrieval Type 2: Dense (Vector) Retrieval ← OUR PRIMARY METHOD

```python
query_embedding = model.encode(query, normalize_embeddings=True)
results = collection.query(
    query_embeddings=[query_embedding.tolist()],
    n_results=15
)
```

Embed the query → compare against all pre-stored chunk embeddings → return most similar by cosine distance.

**Pros:** Semantic understanding — "income" finds "revenue" chunks. Handles paraphrases well.
**Cons:** Can miss exact rare terms, specific codes, numbers embedded in text.

---

### Retrieval Type 3: Hybrid Retrieval (BM25 + Dense) ← WHAT WE HAVE IN DEPENDENCIES

```python
# BM25 candidates + Vector candidates → merge → deduplicate → rank
bm25_results = bm25_search(query, top_k=15)
dense_results = vector_search(query, top_k=15)
# Reciprocal Rank Fusion or weighted merge
combined = rrf(bm25_results, dense_results)
```

Run both BM25 and vector search, then merge results using Reciprocal Rank Fusion (RRF) or weighted sum.

**Pros:** BM25 catches exact terms; Dense catches semantics. Combined gives better recall than either alone.
**Cons:** More code. Need to tune weighting. Slightly slower.

**Reciprocal Rank Fusion (RRF) formula:**
```
RRF_score(doc) = Σ 1/(k + rank_in_each_method)
where k is typically 60
```

---

### Retrieval Type 4: Multi-Vector Retrieval (Parent-Child)

Store small child chunks (for precise retrieval) but return larger parent chunks (for richer context) to the LLM.

```
Document Page
 ├── Parent chunk (800 tokens — stored but not embedded)
 │    ├── Child chunk 1 (200 tokens — embedded, retrieved)
 │    ├── Child chunk 2 (200 tokens — embedded, retrieved)
 │    └── Child chunk 3 (200 tokens — embedded, retrieved)
 └── ...

Search: embed small child chunk queries
Return: retrieve parent chunk for LLM context
```

**Pros:** Small chunks = precise retrieval. Large context = rich LLM input.
**Cons:** More complex storage and retrieval logic.

---

### Retrieval Type 5: Multi-Query Retrieval

```python
# LLM generates multiple phrasings of the same question
variations = llm.generate(
    f"Generate 5 different ways to ask: '{question}'"
)
# Run retrieval for each variation
all_results = [retrieve(q) for q in variations]
# Deduplicate and merge
```

If a user asks ambiguously, an LLM generates 3-5 different phrasings and retrieves for all of them. More recall at the cost of speed and LLM calls.

---

### Retrieval Type 6: HyDE (Hypothetical Document Embeddings)

```python
# LLM "hallucinates" what a perfect answer document would look like
hypothetical_doc = llm.generate(f"Write a paragraph that directly answers: {query}")
# Embed the hypothetical document
embedding = model.encode(hypothetical_doc)
# Use that embedding for search (instead of query embedding)
results = vector_search(embedding)
```

Counter-intuitive but effective: embedding a hypothetical answer often retrieves better than embedding the question (because answer vocabulary matches document vocabulary better than question vocabulary).

---

### Retrieval Type 7: Step-Back Retrieval

For specific questions, first retrieve abstract background information, then retrieve the specific answer:
```
"What was TCS Q3 FY2025 revenue?" 
  → Step-back: "TCS annual revenue trends" (broad retrieval)
  → Specific: "TCS Q3 FY2025 revenue" (specific retrieval)
  → Combine both for LLM context
```

---

### ✅ Our Retrieval Choice: Dense Vector Search (primary) + BM25 (dependency included)

```python
# From retrieve.py
def vector_search(self, query_embedding: np.ndarray, top_k: int = TOP_K_RETRIEVAL) -> list:
    results = self.collection.query(
        query_embeddings=[query_embedding.tolist()],
        n_results=top_k,   # top_k = 15
        include=["documents", "metadatas", "distances"]
    )
    chunks = []
    for i in range(len(results["ids"][0])):
        chunks.append(RetrievedChunk(
            id=results["ids"][0][i],
            content=results["documents"][0][i],
            metadata=results["metadatas"][0][i],
            embedding_score=1 - results["distances"][0][i]  # Convert distance → similarity
        ))
    return chunks
```

**Why TOP_K_RETRIEVAL = 15:** We retrieve more than we need (15) to give the reranker a "candidate pool" to work with. Embedding-based retrieval is good but not perfect — some truly relevant chunks might score slightly lower. By getting 15 and reranking, we increase the chance that the best chunks survive to the LLM.

**The BM25 dependency (`rank-bm25==0.2.2`):** `requirements.txt` includes it and the `Retriever` class docstring says "Hybrid retrieval: BM25 + vector search." This sets up the architecture for hybrid retrieval. Currently the primary retrieval is dense vector search, and BM25 is the hybrid component that can complement it. For financial documents with specific regulation IDs and exact figure references, adding BM25 keyword matching would further improve precision.

**Why NOT multi-query retrieval:** Would require an extra LLM call per query just for retrieval. At our Groq pricing, this effectively doubles the per-query cost and adds latency.

**Why NOT HyDE:** Adds LLM call latency (generate hypothetical answer → embed it). Works best for very broad or abstract questions. Our financial queries are specific enough that direct query embedding works well.

---

## RERANKING — ALL TYPES COMPARED

After initial retrieval gives us 15 candidate chunks, reranking assigns more accurate relevance scores to determine which 3 are truly the best.

**Why do we need reranking?**
The bi-encoder (embedding model) compresses each text into one vector independently. It's fast but loses nuance. Two texts that are both somewhat related to the query might have similar embedding scores, even though one is clearly more relevant when you read both carefully. A reranker reads query+document together and catches this nuance.

---

### Reranking Type 1: No Reranking (Naive approach)
Just return the top-K from vector search directly.

**Pros:** Fastest. No extra computation.
**Cons:** Embedding model is a blunt instrument. Top result from embedding might not be the most relevant chunk when compared carefully to the query.

---

### Reranking Type 2: CrossEncoder (Neural Reranker) ← WE USE THIS

```python
from sentence_transformers import CrossEncoder
reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")
pairs = [(query, chunk.content) for chunk in chunks]   # 15 pairs
scores = reranker.predict(pairs)                        # Score each pair
chunks = sorted(chunks, key=lambda c: c.rerank_score, reverse=True)
```

A BERT-based model that takes (query, document) as a SINGLE input and outputs one relevance score. The model sees both texts together — query tokens can attend to document tokens via BERT's self-attention mechanism.

**How it's different from bi-encoder:**
```
Bi-encoder:
  query → [BERT] → vector_A
  chunk → [BERT] → vector_B
  score = cosine(vector_A, vector_B)
  Each encoded INDEPENDENTLY → vectors "summarize" meaning

CrossEncoder:
  [CLS] query [SEP] chunk [SEP] → [BERT] → score
  Encoded TOGETHER → query words attend to chunk words
  BERT literally "reads" both at the same time
  → Much more nuanced relevance judgment
```

**Pros:** Significantly higher precision than bi-encoder alone. Catches cases like:
- Query: "TCS Q3 revenue" → Bi-encoder ranks "TCS employee revenue per head" high (contains all words)
- CrossEncoder correctly ranks "TCS Q3 revenue was ₹62,000 crore" higher

**Cons:** CANNOT be pre-computed (needs both query and chunk together). Must run 15 forward passes per query. ~200ms latency for 15 chunks on CPU. This is why we only rerank the TOP-15 (not all 10,000).

---

### Reranking Type 3: Cohere Rerank API

```python
import cohere
co = cohere.Client("api-key")
results = co.rerank(
    model="rerank-english-v3.0",
    query=query,
    documents=[c.content for c in chunks],
    top_n=3
)
```

Send chunks to Cohere's API; they return relevance scores. The model is much larger and more powerful than local CrossEncoders.

**Pros:** Higher quality than local CrossEncoder. State-of-the-art models.
**Cons:** API cost (~$1 per 1000 rerank calls). Latency from HTTP round-trip. Data leaves your server.

---

### Reranking Type 4: LLM-as-Reranker

```python
prompt = f"Rate relevance of this passage (0-10) to the query: '{query}'\n\nPassage: {chunk}"
score = llm.generate(prompt)
```

Ask an LLM to rate each chunk's relevance. Very accurate but absurdly expensive (15 LLM API calls per query just for reranking).

---

### Reranking Type 5: MonoT5 / RankT5

T5-based rerankers trained specifically for passage ranking. Better than BERT CrossEncoders but larger.

```python
from pygaggle.rerank.transformer import MonoT5
reranker = MonoT5()
```

**Pros:** Higher quality than CrossEncoder BERT models.
**Cons:** Larger model, slower, harder to set up.

---

### Reranking Type 6: Reciprocal Rank Fusion (RRF) — Ensemble

Not a neural model but an algorithm that combines rankings from multiple retrieval methods:

```python
def rrf(ranking_lists, k=60):
    scores = {}
    for ranking in ranking_lists:
        for rank, doc_id in enumerate(ranking):
            scores[doc_id] = scores.get(doc_id, 0) + 1/(k + rank + 1)
    return sorted(scores, key=scores.get, reverse=True)
```

A document ranked 1st by BM25 AND 3rd by vector search gets a higher combined score than one ranked 1st by only one method.

**Pros:** No additional model. Combines multiple signals. Surprisingly effective.
**Cons:** Doesn't capture absolute relevance scores, only relative ranks.

---

### ✅ Our Reranking Choice: CrossEncoder `ms-marco-MiniLM-L-6-v2`

```python
# config.py
RERANKER_MODEL  = "cross-encoder/ms-marco-MiniLM-L-6-v2"
TOP_K_RETRIEVAL = 15   # retrieve 15 candidates
TOP_K_RERANK    = 3    # keep top 3 after reranking

# retrieve.py
self.reranker = CrossEncoder(RERANKER_MODEL)
pairs = [(query, chunk.content) for chunk in chunks]
scores = self.reranker.predict(pairs)
chunks = sorted(chunks, key=lambda c: c.rerank_score, reverse=True)
return chunks[:top_k]   # return top 3
```

**Why ms-marco-MiniLM-L-6-v2:**
- Trained on MS MARCO dataset (real Bing search queries + passages relevance labels) — excellent transfer to financial document search
- MiniLM variant: small (80MB), fast (~200ms for 15 pairs on CPU), still very accurate
- Free and runs locally — no API costs
- The 15→3 funnel is a well-established RAG best practice

**Why NOT Cohere Rerank:** Financial data (annual reports) is sensitive. We don't want to send it to a third-party API. Also adds ~100-200ms network latency.

**Why NOT LLM-as-Reranker:** 15 extra LLM calls per query × Groq API cost × thousands of queries = significant cost. Also slow.

**Why TOP_K_RERANK = 3:**
- LLM context window isn't free. 3 chunks × ~400 tokens = ~1200 tokens of context.
- More than 3 means diminishing returns — 4th and 5th chunks are rarely relevant enough to improve the answer, but do add noise and cost.
- Studies show RAG quality often DECREASES with more than 3-5 chunks because LLMs struggle with "lost in the middle" — they remember the first and last context block better than the middle ones.

---

## LLM — ALL OPTIONS COMPARED

The LLM is the "generation" part of RAG — it reads the retrieved context and writes the final answer.

### LLM Category 1: Cloud API LLMs

**OpenAI GPT-4o:**
- Quality: Excellent
- Speed: Fast
- Cost: ~$5/1M input tokens + $15/1M output tokens
- Privacy: Data sent to OpenAI servers

**Anthropic Claude 3.5 Sonnet:**
- Quality: Excellent (often better than GPT-4o for instruction following)
- Speed: Fast
- Cost: ~$3/1M input + $15/1M output
- Privacy: Data sent to Anthropic servers

**Google Gemini 1.5 Pro:**
- Quality: Excellent
- Speed: Fast
- Cost: ~$3.50/1M input
- Special: 2M token context window — could theoretically fit many chunks

---

### LLM Category 2: Fast Inference APIs

**Groq (LLaMA / Mixtral) ← WE USE THIS:**
- Quality: Very good (LLaMA 3.3 70B is near GPT-4 quality)
- Speed: Fastest available (~800 tokens/second — 10-20x faster than OpenAI)
- Cost: ~$0.59/1M tokens (8-10x cheaper than OpenAI)
- Privacy: Data sent to Groq servers, but open-source model

**Together AI:**
- Runs open-source models (LLaMA, Mistral, etc.)
- Cheaper than OpenAI
- More model options than Groq

**Fireworks AI:**
- Specialized in fast inference for open-source models
- Similar positioning to Groq

---

### LLM Category 3: Local LLMs

**Ollama (local):**
```bash
ollama run llama3.3:70b
```
- Quality: Same as API (it's the same model)
- Speed: Very slow on CPU (~30 tokens/second vs Groq's 800)
- Cost: Free forever
- Privacy: Perfect — data never leaves your machine

**llama.cpp:**
- Run quantized LLMs on CPU
- 4-bit quantized LLaMA 70B requires ~40GB RAM
- Feasible on high-end developer machines, not practical in Docker containers

---

### LLM Category 4: Self-Hosted on GPU

Deploy LLaMA/Mistral on your own GPU server (via vLLM, TGI, etc.):
- Best privacy + good speed + free after GPU cost
- Requires significant infrastructure (A100/H100 GPU)

---

### LLM Comparison Table

| Provider | Model | Quality | Speed | Cost/1M tokens | Privacy |
|---|---|---|---|---|---|
| OpenAI | GPT-4o | ★★★★★ | Fast | ~$5-15 | Moderate |
| Anthropic | Claude 3.5 | ★★★★★ | Fast | ~$3-15 | Moderate |
| **Groq** | **LLaMA 3.3 70B** | **★★★★☆** | **★★★★★** | **~$0.59** | **Good** |
| Together AI | LLaMA 3.3 70B | ★★★★☆ | ★★★★ | ~$0.90 | Good |
| Local Ollama | LLaMA 3.3 70B | ★★★★☆ | ★★ (CPU) | Free | ★★★★★ |
| Local GPU | LLaMA 3.3 70B | ★★★★☆ | ★★★★ | Free (hw cost) | ★★★★★ |

---

### ✅ Our LLM Choice: Groq + LLaMA 3.3 70B

```python
# config.py
LLM_MODEL    = "llama-3.3-70b-versatile"
LLM_BASE_URL = "https://api.groq.com/openai/v1"

# retrieve.py
client = OpenAI(api_key=GROQ_API_KEY, base_url=LLM_BASE_URL)
response = client.chat.completions.create(
    model=LLM_MODEL,
    messages=[
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_message}
    ],
    temperature=0,    # Zero = deterministic
    max_tokens=1024
)
```

**Why Groq:**
1. **Cost:** 8-10x cheaper than OpenAI ($0.59 vs $5-15 per 1M tokens). For a financial tool handling potentially thousands of queries per day, cost compounds.
2. **Speed:** Groq's LPU (Language Processing Unit) hardware runs LLaMA at ~800 tokens/second. OpenAI runs ~100-200 tokens/second. Faster answers = better UX.
3. **OpenAI-compatible API:** Uses the same Python SDK (`openai` library), just change `base_url`. Zero code change needed to switch providers.
4. **LLaMA 3.3 70B quality:** Meta's LLaMA 3.3 70B is extremely capable — comparable to GPT-4 for structured reasoning tasks like financial Q&A. It's especially good at following strict instructions (like "cite sources," "don't use external knowledge").

**Why `temperature=0`:**
```
temperature controls randomness:
  temperature=0   → Same input ALWAYS gives same output. Deterministic.
  temperature=0.5 → Slightly creative, some variation
  temperature=1.0 → Creative, high variation, good for writing
  temperature=1.5 → Very random, often incoherent

For factual financial Q&A: we want ZERO creativity.
"What was TCS revenue?" should always give the same answer.
temperature=0 also makes the system easier to test and debug.
```

**Why `max_tokens=1024`:**
- Limits answer to ~750-800 words
- Prevents LLM from writing a 5-page essay when a 2-sentence answer is needed
- Also limits API cost (we pay per output token)

**Why NOT local Ollama:** LLaMA 70B on CPU takes ~30 seconds per response. Users won't wait that long. On GPU: no GPU in our Docker setup.

**Why NOT GPT-4o:** 8x more expensive. For financial document lookup (not creative writing or complex multi-step reasoning), GPT-4o's additional capability doesn't justify the cost premium.

---

## 7. Vector Databases — ALL TYPES COMPARED

A vector database stores high-dimensional vectors and supports fast approximate nearest-neighbor (ANN) search — finding the K vectors most similar to a query vector.

### Why Not Just Use a Regular Database?

```sql
-- Regular SQL (PostgreSQL) — would need to compare EVERY row:
SELECT *, 
       1 - (embedding <=> query_embedding) AS similarity
FROM chunks
ORDER BY similarity DESC
LIMIT 15;
-- This is an O(N) scan — with 10,000 chunks it's fast
-- But with 1,000,000 chunks it becomes very slow
```

Regular databases can compute cosine similarity, but they do it as a full table scan (compare every row). For small datasets this works. For millions of vectors, you need specialized index structures (HNSW, IVF) that only vector DBs provide efficiently.

---

### Vector DB Option 1: ChromaDB ← WE USE THIS

```python
import chromadb
client = chromadb.PersistentClient(path="./db")
collection = client.get_or_create_collection("filingiq")
collection.add(ids=ids, documents=docs, embeddings=embeddings, metadatas=metas)
results = collection.query(query_embeddings=[qe], n_results=15)
```

Python-native vector database. Stores data in SQLite + HNSW files.

**Pros:** Trivially simple Python API. Persistent storage. Handles metadata filtering. Free. No separate server needed. Auto-manages HNSW index.
**Cons:** Not designed for 100M+ vectors. No distributed mode. Limited advanced query options.

---

### Vector DB Option 2: FAISS (Facebook AI Similarity Search)

```python
import faiss
index = faiss.IndexFlatIP(384)       # Inner product index (for normalized vectors)
index.add(embeddings)                # Add all chunk embeddings
D, I = index.search(query_emb, 15)  # Returns distances and indices
```

Pure C++ library (Python bindings available). The most widely used vector search library.

**Pros:** Blazing fast. Multiple index types (Flat, IVF, HNSW, PQ). Battle-tested at scale.
**Cons:** Library only — no persistence, no metadata storage, no server. You must handle persistence yourself (save/load index files). Must store metadata separately (dict/database). More code needed.

---

### Vector DB Option 3: Pinecone

Cloud-only managed vector database. Sign up, create index, push vectors via API.

**Pros:** Zero ops. Infinite scalability. Real-time upserts. Good filtering.
**Cons:** Cloud-only (data leaves your machine). Monthly cost ($70+/month for production). Internet dependency. Privacy concerns for financial data.

---

### Vector DB Option 4: Weaviate

Open-source vector database with a schema-based approach. Can be self-hosted or cloud.

```python
import weaviate
client = weaviate.Client("http://localhost:8080")
# Define schema first, then add objects, then query
```

**Pros:** Full-featured (multi-tenancy, filtering, hybrid search built-in). Production-grade. Good for complex use cases.
**Cons:** Requires its own Docker container or cloud deployment. Complex setup. YAML schema definitions. Overkill for smaller projects.

---

### Vector DB Option 5: Qdrant

Rust-based vector database. Fast, production-ready, can run as embedded or server mode.

**Pros:** Very fast (Rust). Rich filtering. Payload storage. Scalar quantization.
**Cons:** Separate binary to run, more complex than ChromaDB.

---

### Vector DB Option 6: Milvus

Distributed vector database designed for billion-scale deployments.

**Pros:** Handles billions of vectors. Multiple index types. GPU support. High availability.
**Cons:** Very heavy infrastructure. Requires ZooKeeper + Etcd + multiple services. Complete overkill for <1M vectors.

---

### Vector DB Option 7: pgvector (PostgreSQL Extension)

Add vector search to a regular PostgreSQL database.

```sql
CREATE EXTENSION vector;
CREATE TABLE chunks (id TEXT, content TEXT, embedding VECTOR(384), metadata JSONB);
SELECT * FROM chunks ORDER BY embedding <-> query_embedding LIMIT 15;
```

**Pros:** If you already have PostgreSQL, just add an extension. SQL queries for filtering. Full ACID compliance.
**Cons:** Slower than dedicated vector DBs for very large datasets. Less optimized.

---

### Vector DB Option 8: LanceDB

New columnar vector database with excellent Python integration and on-disk storage.

**Pros:** Fast, disk-efficient, good Python API, embedded mode like ChromaDB.
**Cons:** Newer/less battle-tested than ChromaDB.

---

### Vector DB Comparison Table

| Database | Storage | Hosting | Ease | Scale | Cost | Best For |
|---|---|---|---|---|---|---|
| **ChromaDB** ← ours | Local SQLite+HNSW | Embedded | ★★★★★ | Medium | Free | Prototypes to medium prod |
| FAISS | Local binary | Library | ★★★ | Large | Free | Maximum speed, custom pipelines |
| Pinecone | Cloud | Managed | ★★★★★ | Huge | $$$$ | Cloud-first, no ops teams |
| Weaviate | Local/Cloud | Server | ★★★ | Large | Free/paid | Complex schemas, hybrid search |
| Qdrant | Local/Cloud | Server | ★★★★ | Large | Free/paid | Production with more features |
| Milvus | Distributed | Server cluster | ★★ | Billions | Free | Enterprise billion-scale |
| pgvector | PostgreSQL | DB server | ★★★★ | Large | Free | Existing PG users |
| LanceDB | Local columnar | Embedded | ★★★★ | Large | Free | Embedded, disk-efficient |

---

### ✅ Our Choice: ChromaDB with PersistentClient

```python
# ingest.py
client = chromadb.PersistentClient(path=CHROMA_PATH)   # CHROMA_PATH = "./db"
collection = client.get_or_create_collection(
    name="filingiq",
    metadata={"model": EMBEDDING_MODEL}
)

# retrieve.py
client = chromadb.PersistentClient(path=chroma_path)
collection = client.get_collection(name="filingiq")
print(f"✅ ChromaDB collection loaded ({collection.count()} chunks)")
```

**Why ChromaDB:**

1. **Zero infrastructure:** No separate server, no Docker container for the DB itself. Python library that reads/writes to `./db` directory. Startup time is milliseconds.

2. **Persistence:** `PersistentClient` saves everything to disk. Run ingestion once, the database persists forever. Restart the Python process → database still there.

3. **Handles everything in one place:** Stores text + embedding vectors + metadata. No need for a separate metadata store.

4. **HNSW index auto-managed:** You don't need to build or configure the index. ChromaDB builds and manages HNSW automatically as you add data.

5. **Our scale (7,000-10,000 chunks):** Far below ChromaDB's pain points. ChromaDB handles up to ~500,000-1,000,000 vectors comfortably. We have 10,000.

6. **Docker-compatible:** The `./db` directory is mounted as a Docker volume (`./db:/app/db`). Database lives on the host, container reads/writes it. Database persists across container restarts.

**What ChromaDB stores on disk:**
```
./db/
├── chroma.sqlite3          ← SQLite: metadata, text content, collection definitions
└── [collection-uuid]/
    ├── data_level0.bin     ← HNSW graph: the vector similarity index
    ├── header.bin          ← Index configuration
    └── length.bin          ← Vector count
```

**What `get_or_create_collection` does:** If "filingiq" collection exists (from a previous run), open it. If not, create it. This makes ingest.py idempotent — safe to run multiple times.

**Why NOT FAISS:** FAISS is faster but doesn't store metadata or text. We'd need a separate SQLite database for metadata, code to sync IDs between them, manual persistence (save/load HNSW files). ChromaDB does all this for free.

**Why NOT Pinecone:** Annual reports contain sensitive financial data. We don't want this leaving our server. Also Pinecone costs $70+/month minimum.

---

## 8. The API Layer (`api.py`)

```python
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="FilingIQ API", description="RAG system for Indian company filings", version="1.0.0")
```

### FastAPI vs Other Options

| Framework | Performance | Auto Docs | Type Safety | Async | Best For |
|---|---|---|---|---|---|
| **FastAPI** ← ours | ★★★★★ | ✅ Swagger auto-gen | ✅ Pydantic | ✅ Native | Modern Python APIs |
| Flask | ★★★ | ❌ Manual | ❌ Optional | ⚠️ Extensions | Simple APIs, legacy |
| Django REST | ★★★ | ⚠️ Manual | ⚠️ Serializers | ⚠️ Limited | Full-stack with admin |
| aiohttp | ★★★★★ | ❌ Manual | ❌ | ✅ Native | Raw performance |

**Why FastAPI:**
- **Pydantic models** validate request/response automatically — if frontend sends wrong data type, FastAPI returns a clear error instead of crashing
- **Swagger docs** at `/docs` — auto-generated interactive API documentation
- **Async/await** — handles multiple requests concurrently without blocking
- **Type hints** make the code self-documenting

### The Two Endpoints Explained

```python
@app.post("/query", response_model=QueryResponse)
# Full details: returns answer + source details + relevance scores
# Use for: CLI debugging, API integrations, developers
{
  "answer": "TCS revenue was ₹2,55,324 crore [SOURCE 1]",
  "sources": [{"id": "tcs_p83_c2", "company": "TCS", "year": "FY2025", 
               "page": 83, "relevance": 0.91, "content": "Revenue from..."}],
  "chunks_used": 3
}

@app.post("/chat", response_model=SimpleQueryResponse)  
# Simple version: returns answer + source strings
# Use for: frontend UI, mobile apps, non-technical users
{
  "answer": "TCS revenue was ₹2,55,324 crore [SOURCE 1]",
  "sources": ["TCS | FY2025 | Page 83", "TCS | FY2025 | Page 84"]
}
```

### Startup Event — Why Load Once

```python
retriever = None

@app.on_event("startup")
async def startup_event():
    global retriever
    retriever = Retriever(chroma_path=CHROMA_PATH)
```

Loading `SentenceTransformer` + `CrossEncoder` + ChromaDB connection takes 3-6 seconds. If we initialized a new `Retriever` for every request, users would wait 5+ seconds before any answer starts being computed. Loading once at startup means every subsequent request skips this overhead.

### CORS Middleware

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**What CORS is:** Browser security rule — a webpage at `http://localhost:3000` is NOT allowed to call `http://localhost:8000` by default (different ports = different "origins"). This is called the Same-Origin Policy.

**What CORS middleware does:** Adds HTTP headers to responses that tell browsers: "Yes, I allow requests from other origins." With `allow_origins=["*"]`, any frontend can call this API.

**Why needed here:** Our frontend runs on port 3000 (Python HTTP server). Our API runs on port 8000 (uvicorn). Without CORS, every fetch call from the frontend would fail with "CORS policy blocked."

---

## 9. Configuration (`config.py`)

```python
import os
from dotenv import load_dotenv
load_dotenv()   # Read .env file into environment

GROQ_API_KEY    = os.getenv("GROQ_API_KEY")     # Secret: from .env file
LLM_MODEL       = "llama-3.3-70b-versatile"
LLM_BASE_URL    = "https://api.groq.com/openai/v1"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
RERANKER_MODEL  = "cross-encoder/ms-marco-MiniLM-L-6-v2"
CHUNK_SIZE      = 400
CHUNK_OVERLAP   = 50
TOP_K_RETRIEVAL = 15
TOP_K_RERANK    = 3
CHROMA_PATH     = "./db"
DATA_PATH       = "./data/raw"
```

**Why a single config file?** Every important hyperparameter in one place. Want to experiment with chunk size 200 instead of 400? Change one line. Want to switch to a better embedding model? Change one line. The alternative — hardcoding values scattered across 4 files — makes experimentation painful and error-prone.

**`python-dotenv` + `.env` file pattern:**
```bash
# .env file (NOT committed to git)
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxx
```
```python
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
```

The API key is not in the source code — it's in a `.env` file excluded by `.gitignore`. This is security best practice. When running in Docker, the key is passed as an environment variable (`-e GROQ_API_KEY=...` or via docker-compose `environment:`).

### The Filing Registry

```python
FILING_REGISTRY = [
    {"file": "reliance_annual_report_fy2024.pdf", 
     "company": "Reliance Industries", 
     "doc_type": "annual_report", 
     "year": "FY2024"},
    # ... 10 more entries
]
```

**Why this exists:** During ingestion, we need to know what metadata to attach to each PDF. The registry maps filenames to human-readable metadata. Adding a new document to the system is a one-line change here + placing the PDF in `./data/raw/`.

---

## 10. Docker — Complete Explanation

### What Docker Is

Docker packages an application with ALL its dependencies into a "container" — an isolated environment that:
- Has its own Python installation
- Has all libraries pre-installed
- Has the application code
- Can run identically on any machine (Windows, Mac, Linux, cloud)

**The problem Docker solves:**
```
Without Docker:
  "Works on my machine" — you have Python 3.12, your teammate has 3.9
  Library version conflicts — they have chromadb 1.4.0, you have 1.5.9
  OS differences — Windows vs Linux path separators
  
With Docker:
  Everyone runs the SAME container image
  Same Python version, same library versions, same OS (Linux)
  Guaranteed reproducibility
```

### Dockerfile Line by Line

```dockerfile
FROM python:3.12-slim
```
Start from the official Python 3.12 "slim" image. "slim" = stripped down — no dev tools, no compilers, no man pages. Reduces base image size from ~1GB to ~150MB.

```dockerfile
WORKDIR /app
```
Set `/app` as the working directory inside the container. All subsequent COPY, RUN, CMD commands execute relative to `/app`.

```dockerfile
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*
```
Install `curl` — needed for the health check command. `rm -rf /var/lib/apt/lists/*` removes the package cache after installation to reduce image size (saves ~30MB).

```dockerfile
COPY requirements.txt .
RUN pip install --no-cache-dir --retries 5 --default-timeout=1000 -r requirements.txt || \
    pip install --no-cache-dir --retries 5 --default-timeout=1000 -r requirements.txt
```
Copy requirements.txt first, then install dependencies. **Why copy requirements first, not all code?** Docker caches each layer. If you copy all code first, any code change invalidates the pip install cache and forces a full reinstall. By copying requirements.txt separately, pip install only re-runs when requirements change — not on every code edit. `--retries 5` handles transient network failures during large downloads (sentence-transformers + chromadb are large).

```dockerfile
COPY config.py .
COPY src/ ./src/
COPY db/ ./db/            # Pre-built ChromaDB database!
COPY frontend/ ./frontend/
```
Copy application code. Importantly, `db/` contains the already-built ChromaDB from ingestion. Container starts ready to serve queries immediately.

```dockerfile
EXPOSE 8000 3000
```
Declare that this container will use ports 8000 (API) and 3000 (frontend). This is documentation — doesn't actually open ports. The `-p` flag in `docker run` or `ports:` in docker-compose actually maps host ports.

```dockerfile
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1
```
Docker health check:
- `--interval=30s`: Check every 30 seconds
- `--timeout=10s`: Curl must respond within 10 seconds
- `--start-period=5s`: Don't check for 5 seconds after container starts (give it time to boot)
- `--retries=3`: Mark unhealthy only after 3 consecutive failures
- `curl -f`: `-f` flag = "fail" — curl exits with non-zero code if HTTP error returned

```dockerfile
CMD ["sh", "-c", "python -m http.server 3000 --directory frontend & python -m uvicorn src.api:app --host 0.0.0.0 --port 8000"]
```
Start command — runs two processes:
1. `python -m http.server 3000 --directory frontend` — serves `frontend/index.html` on port 3000 (the browser UI)
2. `python -m uvicorn src.api:app --host 0.0.0.0 --port 8000` — serves the FastAPI backend
3. `&` — put first command in background, start second in foreground
4. `--host 0.0.0.0` — listen on all network interfaces (necessary for Docker port mapping)

### docker-compose.yml Line by Line

```yaml
version: '3.8'

services:
  filingiq-api:
    build: .                           # Build from Dockerfile in current directory
    ports:
      - "8000:8000"                    # HOST:CONTAINER port mapping (API)
    environment:
      - GROQ_API_KEY=${GROQ_API_KEY}   # Read from host .env, pass to container
      - CHROMA_PATH=./db
      - DATA_PATH=./data/raw
    volumes:
      - ./db:/app/db                   # Mount host db/ ↔ container /app/db
      - ./data/raw:/app/data/raw       # Mount host PDFs ↔ container data folder
    restart: always                    # Auto-restart on crash
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
```

**Volumes are critical:**
- `./db:/app/db` — The ChromaDB lives on the host machine's `./db` folder. Container reads/writes there. If container crashes and restarts, database survives.
- `./data/raw:/app/data/raw` — Host's PDFs are visible inside container. You can add new PDFs to `./data/raw/` on your machine and run ingestion inside the container; results go back to `./db/` on the host.

**`restart: always`:** Production reliability. If the Python process crashes (unhandled exception, OOM), Docker automatically restarts the container. Combined with the health check, Docker can catch a "zombie" container (running but not responding) and restart it.

**`${GROQ_API_KEY}`:** docker-compose reads from the host's `.env` file automatically and substitutes `${GROQ_API_KEY}` with the actual value. The API key is never hardcoded in `docker-compose.yml`.

---

## 11. Complete Data Flow Diagram

```
┌──────────────────────────────────────────────────────────────────────────────────┐
│                     FILINGIQ RAG SYSTEM — END TO END                             │
└──────────────────────────────────────────────────────────────────────────────────┘

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
STAGE 1: INGESTION  (run once, takes ~5-15 mins, output lives in ./db/)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

./data/raw/ (11 PDFs)
 ├── reliance_annual_report_fy2024.pdf
 ├── reliance_annual_report_fy2025.pdf
 ├── tcs_annual_report_fy2025.pdf
 └── sebi_regulation_lodr_2015.pdf ...
           │
           ▼ config.py FILING_REGISTRY tells us: company, year, doc_type
           │
   ┌───────────────────────────────────────────┐
   │  detect_pdf_type()  [PyMuPDF / fitz]      │
   │  Check: text_pages with >50 chars?        │
   │  Result: "text" → proceed                 │
   │          "scanned" → skip (warn)          │
   └───────────────┬───────────────────────────┘
                   │ (text PDFs only)
                   ▼
   ┌───────────────────────────────────────────┐
   │  parse_pdf()  [fitz.get_text("blocks")]   │
   │  For each page:                           │
   │    For each block (with coordinates):     │
   │      is_header_footer()? → skip top/bot 8%│
   │      block_type==0 (text)? → keep        │
   │      clean_text() → fix artifacts         │
   │  → Document(content, metadata) per page   │
   └───────────────┬───────────────────────────┘
                   │ ~300 Documents (pages)
                   ▼
   ┌───────────────────────────────────────────┐
   │  chunk_document()                         │
   │  CHUNK_SIZE=400 tokens (1600 chars)       │
   │  CHUNK_OVERLAP=50 tokens (200 chars)      │
   │  Smart boundary: '. ' → '.\n' → '\n\n'   │
   │  → Chunk(content, metadata, token_est)    │
   └───────────────┬───────────────────────────┘
                   │ ~7,000-10,000 Chunk objects
                   ▼
   ┌───────────────────────────────────────────┐
   │  embed_and_store_batch(batch_size=16)     │
   │  SentenceTransformer("all-MiniLM-L6-v2") │
   │  model.encode(texts, normalize=True)      │
   │  → 384-dimensional float32 array         │
   │  gc.collect() after each batch (RAM opt)  │
   └───────────────┬───────────────────────────┘
                   │ 384-dim vectors
                   ▼
   ┌───────────────────────────────────────────┐
   │  ChromaDB PersistentClient(path="./db")   │
   │  collection.add(                          │
   │    ids=chunk_ids,                         │
   │    documents=texts,                       │
   │    embeddings=vectors,                    │
   │    metadatas=[company, year, page, ...]   │
   │  )                                        │
   │  → HNSW index built on disk              │
   └───────────────────────────────────────────┘
                   │
                   ▼
            ./db/  (persisted forever)
            ├── chroma.sqlite3 (text + metadata)
            └── [uuid]/ (HNSW vectors)


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
STAGE 2: RETRIEVAL + GENERATION  (every user query, ~1-3 seconds total)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

User types: "What was TCS total revenue in FY2025?"
           │
           ▼ (Browser)
  frontend/index.html
  fetch("http://localhost:8000/chat", {method:"POST", body: JSON.stringify({question:"..."})})
           │
           ▼ (FastAPI)
  src/api.py  →  POST /chat  →  chat_endpoint(request)
           │
           ▼
  retriever.retrieve(question, top_k=3)
           │
           ├──► embed_query()
           │    SentenceTransformer.encode(question, normalize=True)
           │    → query_vector [384 floats]
           │    Time: ~10ms
           │
           ├──► vector_search(top_k=15)
           │    collection.query(query_embeddings=[query_vector], n_results=15)
           │    ChromaDB HNSW graph traversal
           │    → 15 RetrievedChunk objects with embedding_score
           │    Time: ~5ms
           │
           └──► rerank(top_k=3)
                CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")
                pairs = [(question, chunk.content) for each of 15 chunks]
                scores = reranker.predict(pairs)   ← 15 forward passes
                Sort by score → keep top 3
                Time: ~200ms
           │
           ▼
  top-3 RetrievedChunk objects:
  {
    content: "Revenue from Operations for FY2025 stood at ₹2,55,324 crore...",
    metadata: {company:"TCS", year:"FY2025", page_number:83},
    rerank_score: 0.94
  }
           │
           ▼
  format_context()
  → SOURCE BLOCK string:
    "[SOURCE 1] TCS | FY2025 | Page 83
     Relevance: 0.94
     Revenue from Operations for FY2025 stood at ₹2,55,324 crore, growth of 5.6%..."
           │
           ▼
  generate_answer()
  OpenAI(api_key=GROQ_API_KEY, base_url="https://api.groq.com/openai/v1")
  .chat.completions.create(
    model="llama-3.3-70b-versatile",
    temperature=0,
    max_tokens=1024,
    messages=[SYSTEM_PROMPT, SOURCE_BLOCKS + QUESTION]
  )
  → API call to Groq servers
  Time: ~500-1000ms
           │
           ▼
  LLM writes answer:
  "TCS reported Revenue from Operations of ₹2,55,324 crore for FY2025, 
   representing a growth of 5.6% year-over-year. [SOURCE 1]"
           │
           ▼
  API returns JSON:
  {"answer": "TCS reported...", "sources": ["TCS | FY2025 | Page 83"]}
           │
           ▼
  frontend renders: answer text + source chips
```

---

## 12. Key Code Snippets Explained

### Snippet 1: Dataclasses

```python
from dataclasses import dataclass

@dataclass
class Document:
    content: str
    metadata: dict

@dataclass
class Chunk:
    content: str
    metadata: dict
    token_estimate: int

@dataclass
class RetrievedChunk:
    id: str
    content: str
    metadata: dict
    embedding_score: float
    rerank_score: float = 0.0    # Default value
```

**What it does:** Creates structured data containers. `@dataclass` auto-generates `__init__`, `__repr__`, and `__eq__` methods.

**Why not plain dictionaries?**
```python
# Dictionary approach — error-prone:
chunk = {"content": "Revenue grew...", "metadata": {...}, "token_est": 100}
chunk["token_estimate"]  # KeyError! Typo in key name

# Dataclass approach — safe:
chunk = Chunk(content="Revenue grew...", metadata={...}, token_estimate=100)
chunk.token_estimate  # Always works. IDE autocomplete works. Type-checked.
```

---

### Snippet 2: Memory-Optimized Batch Processing

```python
def embed_and_store_batch(chunks: list, batch_size: int = 16):
    model = SentenceTransformer(EMBEDDING_MODEL)
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    collection = client.get_or_create_collection(name="filingiq")

    for i in tqdm(range(0, len(chunks), batch_size)):
        batch = chunks[i:i+batch_size]           # Take 16 chunks
        texts = [c.content for c in batch]

        embeddings = model.encode(texts, batch_size=8, normalize_embeddings=True)

        collection.add(
            ids=[c.metadata["chunk_id"] for c in batch],
            documents=texts,
            embeddings=embeddings.tolist(),
            metadatas=[c.metadata for c in batch]
        )

        del embeddings    # ← DELETE immediately after use
        gc.collect()      # ← Force Python garbage collection
```

**What each part does:**
- `tqdm(range(...))` — progress bar showing "100/625 batches" during ingestion
- `batch_size=8` in `model.encode` — the inner embedding batch (different from outer loop batch)
- `del embeddings` — NumPy array of shape (16, 384) × float32 = 24KB per batch. If not deleted, Python may accumulate hundreds of these before garbage collecting. With 625 batches total, that's ~15MB of unreleased arrays.
- `gc.collect()` — forces Python's garbage collector to run now, freeing deleted objects immediately rather than waiting

**Why `batch_size=16` for the outer loop:**
- Embedding 16 chunks at once uses ~24KB RAM for the result array — tiny
- Embedding all 10,000 chunks at once would use: 10,000 × 384 × 4 bytes = 15MB in the embedding array + overhead = potential OOM on constrained Docker containers

---

### Snippet 3: Smart Boundary Chunking

```python
while start_idx < len(text):
    end_idx = min(start_idx + char_size, len(text))    # Target end position

    if end_idx < len(text):    # Not at end of text
        for delim in ['. ', '.\n', '\n\n', '\n']:      # Try boundaries in priority order
            last_delim = text.rfind(delim, start_idx, end_idx)  # Search BACKWARD from target
            if last_delim > start_idx:
                end_idx = last_delim + len(delim)      # Extend to include the delimiter
                break

    chunk_text = text[start_idx:end_idx].strip()
    if chunk_text:
        chunks.append(Chunk(...))

    start_idx = end_idx - overlap_chars    # Next chunk starts with overlap
    if start_idx <= 0:
        break
```

**`text.rfind(delim, start_idx, end_idx)`:**
- `rfind` = search backwards ("right find")
- Searches for `delim` within `[start_idx, end_idx]` range
- Returns the LAST occurrence within range
- Why backwards? We want the boundary closest to (but not exceeding) our target size

**Priority of delimiters:**
1. `'. '` — sentence end (period + space). Best: ends a complete thought.
2. `'.\n'` — sentence end followed by newline. Also good.
3. `'\n\n'` — paragraph break. Good structural boundary.
4. `'\n'` — line break. Acceptable fallback.
5. (implicit) If none found within range, cut at character position (rarely happens in well-formatted text)

---

### Snippet 4: Distance to Similarity Conversion

```python
results = self.collection.query(
    query_embeddings=[query_embedding.tolist()],
    n_results=top_k,
    include=["documents", "metadatas", "distances"]
)

embedding_score = 1 - results["distances"][0][i]
```

**ChromaDB distance types:**
- ChromaDB defaults to **cosine distance** (range 0 to 2, where 0 = identical, 2 = opposite)
- We want **cosine similarity** (range -1 to 1, where 1 = identical, -1 = opposite)
- Since our embeddings are normalized: `similarity = 1 - cosine_distance`

**Why normalized embeddings make this work:** For unit-length vectors, cosine distance = 1 - cosine similarity. The `normalize_embeddings=True` in encoding ensures all vectors have length 1, making this conversion valid.

---

### Snippet 5: CrossEncoder Reranking

```python
pairs = [(query, chunk.content) for chunk in chunks]    # List of tuples
scores = self.reranker.predict(pairs)                    # Batch inference

for chunk, score in zip(chunks, scores):
    chunk.rerank_score = float(score)

chunks = sorted(chunks, key=lambda c: c.rerank_score, reverse=True)
return chunks[:top_k]    # Keep top-3
```

**`reranker.predict(pairs)`:**
- Takes a list of (query, document) pairs
- Runs them all through the CrossEncoder in one batch (efficient)
- Returns a numpy array of scores
- Scores are raw logits — positive = relevant, negative = not relevant, no fixed range

**`float(score)`:** CrossEncoder returns numpy floats. We cast to Python float for JSON serialization (numpy floats can cause serialization issues in some contexts).

**`sorted(..., reverse=True)`:** Sort from highest score to lowest. The first element after sorting is the most relevant chunk.

---

### Snippet 6: System Prompt Engineering

```python
SYSTEM_PROMPT = """You are FilingIQ, a financial research assistant for Indian company filings.

RULES:
1. Answer ONLY using the provided SOURCE BLOCKS
2. Cite every fact: [SOURCE N] after each sentence with a claim
3. If context is insufficient, respond: "The indexed documents do not contain sufficient information to answer this question."
4. Do NOT use training knowledge about these companies
5. Reproduce numbers exactly as they appear

Format citations as: "Statement here. [SOURCE N]"
"""
```

**Why each rule exists:**

**Rule 1 (ONLY source blocks):** Without this, LLMs blend document facts with training data. They might give correct-sounding but stale answers. This forces grounding.

**Rule 2 (cite every fact):** Makes every claim traceable. A user reading "₹2,55,324 crore [SOURCE 1]" can verify by going to TCS FY2025 Page 83. Also forces LLM to actually use the source blocks rather than paraphrasing from memory.

**Rule 3 (insufficient info response):** Without explicit "I don't know" permission, LLMs try to answer anyway — and hallucinate. Explicitly allowing the refusal response prevents hallucination for out-of-scope questions.

**Rule 4 (no training knowledge):** LLaMA 3.3 was trained on internet data including TCS/Reliance press releases. Without this rule, it might mix 2023 training data with 2025 document data. The rule creates strict isolation.

**Rule 5 (exact numbers):** LLMs naturally paraphrase. "₹2,55,324 crore" becomes "approximately ₹2.55 lakh crore" in paraphrase. For financial data, exact figures matter — rounding can misrepresent regulatory thresholds, covenant limits, etc.

---

### Snippet 7: FastAPI Startup + Global State

```python
retriever = None    # Module-level variable

@app.on_event("startup")
async def startup_event():
    global retriever
    try:
        retriever = Retriever(chroma_path=CHROMA_PATH)
        print(f"✅ Retriever initialized with {retriever.collection.count()} chunks")
    except Exception as e:
        print(f"❌ Failed to initialize retriever: {e}")

@app.post("/chat")
async def chat_endpoint(request: QueryRequest):
    if not retriever or not retriever.collection:
        raise HTTPException(status_code=503, detail="Service not initialized")
    # ...
```

**`global retriever`:** Python scoping rule — functions can READ outer scope variables, but to WRITE to them, you must declare `global`. Without `global retriever`, the line `retriever = Retriever(...)` would create a NEW local variable that disappears when the function ends.

**`status_code=503`:** HTTP 503 = "Service Unavailable." The correct HTTP status code for "server is up but not ready to handle requests." Clients can retry after seeing 503. (400 = client error, 500 = unexpected server error, 503 = expected temporary unavailability.)

---

## 13. Common RAG Mistakes & How We Avoid Them

### Mistake 1: Chunk Size Too Small

❌ **Bad:** CHUNK_SIZE = 50 tokens
```
Retrieved chunk: "Revenue grew by"  ← useless without the number!
```

✅ **Our fix:** CHUNK_SIZE = 400 tokens — full paragraphs with complete thoughts.

---

### Mistake 2: No Overlap

❌ **Bad:** CHUNK_OVERLAP = 0

Key sentence spans chunk boundary → split into two chunks, each ranked lower than the unified sentence.

✅ **Our fix:** CHUNK_OVERLAP = 50 tokens — boundary sentences appear in both adjacent chunks.

---

### Mistake 3: Raw Distance as Score (Not Converting)

❌ **Bad:**
```python
score = results["distances"][0][i]   # Raw distance: lower = better
# Sort by score descending → lowest distance (best) ranks LAST!
```

✅ **Our fix:** `embedding_score = 1 - distance` — higher score = more relevant.

---

### Mistake 4: Returning Too Many Chunks to LLM

❌ **Bad:** Pass all 15 retrieved chunks to LLM.

Research shows LLMs suffer from "lost in the middle" — they better process information at the start and end of context. With 15 chunks, chunks 5-10 are often ignored.

✅ **Our fix:** Rerank 15 → keep TOP_K_RERANK = 3. Only the 3 most relevant chunks reach the LLM.

---

### Mistake 5: Not Saving Metadata During Ingestion

❌ **Bad:** Store only chunk text in ChromaDB.
```python
collection.add(ids=ids, documents=texts, embeddings=embeddings)
# No metadata!
```
Retrieved chunks can't be cited — you don't know which document or page they came from.

✅ **Our fix:** Every chunk stores `company`, `year`, `page_number`, `source_file`, `chunk_id`.

---

### Mistake 6: Using Embedding Model for Final Ranking

❌ **Bad:** Trust embedding similarity as final relevance score.

Bi-encoders compress each text to one vector independently. They're good for recall but imprecise for ranking.

✅ **Our fix:** Two-stage: embedding for recall (15 candidates) + CrossEncoder for precise ranking (top 3).

---

### Mistake 7: LLM Temperature > 0 for Factual Q&A

❌ **Bad:** `temperature=0.7`

LLM might paraphrase numbers, add creative interpretation, or "hallucinate" plausible-sounding variations.

✅ **Our fix:** `temperature=0` — completely deterministic. Same question always gives same answer. Easier to test, debug, and trust.

---

### Mistake 8: Loading Models Per Request

❌ **Bad:**
```python
@app.post("/chat")
async def chat_endpoint(request):
    model = SentenceTransformer("all-MiniLM-L6-v2")  # Load EVERY request!
    reranker = CrossEncoder("cross-encoder/...")       # Load EVERY request!
```
5-second startup delay on every single request.

✅ **Our fix:** Load at startup (`@app.on_event("startup")`), store as global, reuse across all requests.

---

### Mistake 9: Embedding Query and Chunks with Different Models

❌ **Bad:** Embed chunks with model A (during ingestion), embed query with model B (during retrieval).

Different models produce vectors in completely different mathematical spaces. Cosine similarity between them is meaningless.

✅ **Our fix:** `EMBEDDING_MODEL = "all-MiniLM-L6-v2"` used in BOTH `ingest.py` and `retrieve.py` via `config.py`.

---

### Mistake 10: Not Including LLM Rules Against Using Training Knowledge

❌ **Bad:** Prompt: "Answer the following question using the provided context if available."

"If available" = LLM will blend context with its training knowledge. For a company that changed CEOs between 2023 (training data) and 2025 (your document), the LLM might answer with the old CEO's name.

✅ **Our fix:** "Do NOT use training knowledge about these companies. Answer ONLY from SOURCE BLOCKS."

---

## 14. Final Decision Summary Table

| Component | Our Choice | Alternatives Considered | Why We Chose Ours |
|---|---|---|---|
| **RAG Type** | Advanced RAG (retrieve→rerank→generate) | Naive RAG, Graph RAG, Agentic RAG | Graph/Agentic overkill for factual lookups; Naive lacks reranking precision |
| **PDF Parser** | PyMuPDF (fitz) block-based | pdfminer, pypdf, OCR, LlamaParse | Block positions → header/footer detection; fastest; no API cost |
| **Chunking Strategy** | Recursive + smart boundary | Fixed char, Sentence, Semantic, Document-structure | Controlled size + semantic completeness without heavy NLP overhead |
| **Chunk Size** | 400 tokens | 50-1000 tokens | One coherent financial paragraph; tested in financial RAG literature |
| **Chunk Overlap** | 50 tokens | 0-100 tokens | Prevents boundary information loss; ~10-15% storage overhead worth it |
| **Embedding Type** | Dense (bi-encoder) | Sparse (BM25), Hybrid, ColBERT, Multimodal | Semantic understanding critical for financial language; BM25 available in deps |
| **Embedding Model** | all-MiniLM-L6-v2 | bge-large, ada-002, e5-large | Free, local, CPU-friendly, 80MB, sufficient quality for formal financial text |
| **Vector DB** | ChromaDB (embedded) | FAISS, Pinecone, Weaviate, Qdrant, pgvector | Zero infrastructure; handles text+vectors+metadata; perfect for 7k-10k chunks |
| **Retrieval Method** | Dense vector search (BM25 in deps) | Pure BM25, Hybrid RRF, Multi-query, HyDE | Dense handles semantic synonyms; BM25 available for hybrid upgrade |
| **Candidate Pool** | TOP_K = 15 | 5, 50, 100 | Enough diversity for reranker to work with; not so many that reranking is slow |
| **Reranker Type** | CrossEncoder (local) | No reranking, Cohere API, LLM-as-reranker, MonoT5 | Free, local, no data leaves server, trained on MS MARCO, fast enough for 15 pairs |
| **Reranker Model** | ms-marco-MiniLM-L-6-v2 | ms-marco-MiniLM-L-12, large CrossEncoders | Good quality-to-speed ratio; MiniLM = smaller/faster; L6 = 6 layers |
| **Final Context** | TOP_K_RERANK = 3 chunks | 1, 5, 10 | Anti "lost in middle"; 3 × 400 tokens = focused, high-quality LLM context |
| **LLM** | Groq + LLaMA 3.3 70B | GPT-4o, Claude 3.5, local Ollama | 8-10x cheaper than OpenAI; fastest inference; OpenAI SDK compatible |
| **LLM Temperature** | 0 (deterministic) | 0.1-1.0 | Financial facts need zero creativity; reproducible answers |
| **API Framework** | FastAPI | Flask, Django, aiohttp | Async, Pydantic validation, auto Swagger docs, type hints |
| **Deployment** | Docker + docker-compose | Raw Python, virtual env, Kubernetes | Reproducible, portable, health checks, auto-restart, volume persistence |

---

*This document explains every component of the FilingIQ RAG pipeline — from the theory of what RAG is, to every type of each component that exists in the field, to exactly why each design decision was made for this specific use case. If you understand everything in this document, you understand production RAG systems.*
