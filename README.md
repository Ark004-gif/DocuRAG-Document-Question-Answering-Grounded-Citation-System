# DocuRAG — Document Question Answering System

A production-grade, document-grounded Question Answering System built with **FastAPI**, **Google Gemini API**, **ChromaDB**, **PyMuPDF**, and **ONNX / SentenceTransformers**.

---

## 📌 Problem Statement

Enterprise organizations deal with vast repositories of unstructured documents (e.g. employee handbooks, corporate policies, financial records). Traditional keyword search fails to answer complex natural language questions, while ungrounded LLMs frequently suffer from hallucinations, inventing facts or exposing sensitive out-of-scope information.

**DocuRAG** solves this problem by enforcing **Strict Retrieval-Augmented Generation (RAG)**:
- Answers are generated using **ONLY** verified text chunks retrieved from indexed documents.
- Any question lacking sufficient grounded context is **refused** cleanly.
- Every answer includes **precise source citations** (filename, page number, chunk ID, and similarity score).

---

## 🏗️ Architecture & Pipeline Flow

```
┌─────────────────┐       ┌────────────────────┐       ┌──────────────────────┐
│  Uploaded PDF   │ ────► │ PyMuPDF Extractor  │ ────► │ Sliding Window       │
│  (1,246 Pages)  │       │ (Clean Text/Pages) │       │ Chunker (800 chars)  │
└─────────────────┘       └────────────────────┘       └──────────┬───────────┘
                                                                  │
                                                                  ▼
┌─────────────────┐       ┌────────────────────┐       ┌──────────────────────┐
│  Gemini Answer  │ ◄──── │ Strict Grounding   │ ◄──── │ ChromaDB Vector      │
│  + Source Citations │   │ Prompt + Context   │       │ Database Search      │
└─────────────────┘       └────────────────────┘       └──────────────────────┘
```

---

## 🛠️ Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Backend API** | Python 3.13, FastAPI, Uvicorn |
| **LLM Generation** | Google Gemini API (`google-genai` SDK) |
| **Vector Database** | ChromaDB (`hnsw:space`: `cosine`) |
| **Embeddings** | Local ONNX `all-MiniLM-L6-v2` / Gemini Embedding API |
| **PDF Extraction** | PyMuPDF (`fitz`) |
| **Frontend UI** | Vanilla HTML5, CSS3 (Glassmorphism), JavaScript |
| **Package Manager** | `uv` |
| **Test Suite** | `pytest`, `fastapi.testclient` |

---

## ✨ Features

- **Large-Scale Document Ingestion**: Efficiently processes 1,000+ page PDF files with page-number preservation.
- **Sliding-Window Chunking**: Configurable `chunk_size=800` and `chunk_overlap=120` to preserve context across boundaries.
- **Entity-Aware Hybrid Retrieval**: Supports exact alphanumeric token filtering (e.g., `EMP-00037`) combined with dense cosine similarity vector search.
- **Grounded Generation & Refusal**: Custom RAG prompt template preventing hallucinations and refusing out-of-scope queries.
- **Source Attribution**: Displays exact filename, page number, and similarity score for every generated answer.
- **Modern Web Interface**: Responsive Web UI with dropzone PDF upload, progress indicators, and interactive search.
- **Security & Validation Controls**: Path traversal sanitization, file size caps (50MB), input length validation, and zero secret leakage.

---

## 🚀 Quickstart & Setup Guide

### 1. Prerequisites & Environment Setup

Ensure `uv` is installed, then clone the repository and set up the virtual environment:

```bash
# Initialize environment and install dependencies
uv sync
```

### 2. Configure API Keys

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key_here
# OR
GOOGLE_API_KEY=your_google_api_key_here
```

### 3. Run Document Ingestion (Optional)

Ingest an enterprise PDF document into the persistent vector database:

```bash
uv run python scripts/ingest.py --file data/documents/enterprise_knowledge_base_10000.pdf
```

### 4. Start Local Application Server

Launch the FastAPI production-like server:

```bash
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Access the application endpoints:
- **Interactive Web UI**: [http://127.0.0.1:8000/ui](http://127.0.0.1:8000/ui)
- **OpenAPI Swagger Docs**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **Health Check**: [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)

---

## 🧪 Running Automated Tests

Run the complete 20-test automated suite (`pytest`):

```bash
uv run pytest
```

Run Phase verification gates:

```bash
uv run python scripts/verify_phase12.py
uv run python scripts/verify_phase13.py
```

---

## 📁 Project Directory Structure

```text
docu-rag/
├── app/
│   ├── config.py              # Application settings & API keys
│   ├── models.py              # Pydantic schemas for queries & sources
│   ├── main.py                # FastAPI endpoints & static routing
│   ├── ingestion/
│   │   ├── loader.py          # PyMuPDF parser & text cleaner
│   │   ├── chunker.py         # Overlapping text chunker
│   │   ├── embedder.py        # Local ONNX & Gemini embedder
│   │   └── service.py         # Ingestion service & ChromaDB storage
│   ├── retrieval/
│   │   └── retriever.py       # Entity-aware vector search & thresholding
│   ├── generation/
│   │   └── generator.py       # Grounded RAG prompt & LLM answer generator
│   ├── rag/
│   │   └── pipeline.py        # Orchestrated end-to-end RAG pipeline
│   ├── evaluation/
│   │   └── evaluator.py       # Observability & evaluation metrics
│   └── static/
│       ├── index.html         # Web UI HTML layout
│       ├── style.css          # Glassmorphism dark theme CSS
│       └── app.js             # Async frontend app logic
├── data/
│   ├── chroma/                # Persistent ChromaDB vector database
│   └── documents/             # Storage for uploaded PDF documents
├── scripts/
│   ├── ingest.py              # Document ingestion CLI tool
│   ├── verify_phase10.py      # Observability benchmark script
│   └── verify_phase13.py      # Production test cases verification
├── tests/
│   ├── test_chunker.py        # Chunker unit tests
│   ├── test_retriever.py      # Retrieval integration tests
│   ├── test_api.py            # FastAPI unit tests with LLM mocks
│   ├── test_errors.py         # Error handling tests
│   └── test_security.py       # Security & validation tests
├── pyproject.toml             # UV project & dependency configuration
└── README.md                  # Project documentation
```
