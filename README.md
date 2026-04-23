## AI Knowledge Assistant (RAG) — FastAPI + FAISS + Hugging Face

A backend API for a **Retrieval-Augmented Generation (RAG)** assistant:

- **Upload PDFs** → split into chunks → embed via **Hugging Face** → index in **FAISS**
- **Ask questions** → retrieve relevant chunks → generate an answer using a **Hugging Face chat model**
- **Store conversations** (and messages) in **SQLite** via SQLAlchemy

### Tech stack

- **API**: FastAPI (`app/main.py`)
- **Vector store**: FAISS persisted to `data/faiss_index/`
- **Ingestion**: `PyPDFLoader` + `RecursiveCharacterTextSplitter`
- **LLM + Embeddings**: `langchain-huggingface` (remote HF endpoints / serverless)
- **DB**: SQLite (default) at `data/rag.db`

---

## Quickstart

### 1) Prerequisites

- **Python**: 3.11+
- A **Hugging Face access token** with permission to call the models you configure

This project is configured as a Python package via `pyproject.toml` and includes a `uv.lock` (recommended: use [uv](https://docs.astral.sh/uv/)).

### 2) Install dependencies

#### Option A: uv (recommended)

```bash
uv sync
```

#### Option B: venv + pip (manual)

```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1

pip install -U pip
pip install -U "faiss-cpu>=1.13.2" "fastapi>=0.136.0" "huggingface-hub>=1.11.0" "langchain>=1.2.15" "langchain-community>=0.4.1" "langchain-huggingface>=1.2.2" "langchain-text-splitters>=1.1.2" "pydantic-settings>=2.14.0" "pypdf>=6.10.2" "python-dotenv>=1.2.2" "python-multipart>=0.0.26" "uvicorn>=0.45.0"
```

### 3) Configure environment variables

Create a `.env` file in the project root (loaded by `app/core/settings.py`).

Required:

```dotenv
HUGGINGFACEHUB_ACCESS_TOKEN=hf_...
HUGGINGFACE_EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
HUGGINGFACE_CHAT_MODEL=mistralai/Mistral-7B-Instruct-v0.2
```

Optional (defaults shown):

```dotenv
APP_NAME=RAG Assistant
APP_VERSION=1.0.0
DEBUG=true
ENVIRONMENT=development
DATABASE_URL=sqlite:///./data/rag.db
```

Notes:

- `HUGGINGFACE_CHAT_MODEL` is passed as `repo_id` to LangChain’s `HuggingFaceEndpoint`.
- `HUGGINGFACE_EMBEDDING_MODEL` is used by `HuggingFaceEndpointEmbeddings`.
- The default SQLite DB path (`./data/rag.db`) is created once you initialize tables.

### 4) Initialize the database

```bash
python scripts/init_db.py
```

### 5) Run the API

```bash
uvicorn app.main:app --reload
```

Open:

- **Health**: `GET /health`
- **Swagger UI**: `GET /docs`
- **OpenAPI JSON**: `GET /openapi.json`

---

## API Overview

Base URL (local): `http://127.0.0.1:8000`

### Health

- **GET** `/health`

Response example:

```json
{
  "status": "ok",
  "app_name": "RAG Assistant",
  "version": "1.0.0"
}
```

### Documents

#### Upload + ingest a PDF

- **POST** `/documents/upload`
- **Body**: `multipart/form-data` with `file` (must be `.pdf`)

Example:

```bash
curl -X POST "http://127.0.0.1:8000/documents/upload" ^
  -H "accept: application/json" ^
  -H "Content-Type: multipart/form-data" ^
  -F "file=@path\to\your.pdf"
```

Response:

```json
{
  "document_id": "…",
  "filename": "your.pdf",
  "status": "processed",
  "pages_loaded": 12,
  "chunks_created": 42
}
```

Where things are stored:

- Uploaded PDFs: `data/uploads/`
- FAISS index: `data/faiss_index/`

#### List documents

- **GET** `/documents`

#### Get a document by id

- **GET** `/documents/{document_id}`

#### Chat constrained to a single document

- **POST** `/documents/{document_id}/chat`
- **JSON body**:

```json
{
  "question": "What is this document about?",
  "conversation_id": null,
  "top_k": 5
}
```

### Chat

#### Ask a question across all ingested documents

- **POST** `/chat/ask`
- **JSON body**:

```json
{
  "question": "Summarize the key points.",
  "conversation_id": null,
  "top_k": 5
}
```

Response (`citations` are derived from chunk metadata):

```json
{
  "answer": "…",
  "conversation_id": "…",
  "citations": [
    {
      "document_id": "…",
      "filename": "your.pdf",
      "chunk_id": "…",
      "page_number": 3,
      "chunk_index": 7,
      "score": 0.123,
      "content": "First 500 chars of the chunk…"
    }
  ],
  "sources_used": 5
}
```

#### Get conversation history

- **GET** `/chat/history/{conversation_id}`

---

## How it works (high level)

- **Ingestion** (`app/services/ingestion_service.py`)
  - Loads PDF pages (`PyPDFLoader`)
  - Splits into chunks (size 1000, overlap 200)
  - Stores chunks in SQLite (`chunks` table)
  - Builds or updates FAISS index on disk (`data/faiss_index/`)
- **Retrieval** (`app/services/retrieval_service.py`)
  - Similarity search with scores (FAISS)
  - Optional filter by `document_id`
  - Builds a labeled context block (`[Source i] file, page n`)
- **Generation** (`app/services/rag_service.py`)
  - Creates/continues a conversation
  - Fetches recent chat history (last 6 messages)
  - Sends `question + context + chat_history` to the HF chat model
  - Returns answer + citations

---

## Development

### Running tests

```bash
python -m pytest -q
```

### Project layout

```text
app/
  api/routes/         # FastAPI endpoints
  core/               # settings, logging, exceptions
  db/                 # SQLAlchemy base + session
  models/             # SQLAlchemy models (Document, Chunk, Conversation, Message)
  repository/         # DB access helpers
  schemas/            # Pydantic request/response models
  services/           # ingestion, retrieval, rag orchestration, HF models
  utils/              # prompts + helpers
  vectorstore/        # FAISS wrapper
scripts/
  init_db.py          # create tables
tests/
  ...                 # ingestion/retrieval/rag tests
data/
  uploads/            # saved PDFs (created at runtime)
  faiss_index/        # FAISS index files (created at runtime)
  rag.db              # SQLite database (created at runtime)
```

---

## Troubleshooting

- `**HUGGINGFACEHUB_ACCESS_TOKEN` missing\*\*: the app will fail at import time because settings are loaded immediately (`app/core/settings.py`).
- **FAISS load errors**: the FAISS store uses `allow_dangerous_deserialization=True`. If the index files are corrupted or incompatible, delete `data/faiss_index/` and re-upload PDFs.
- **No relevant chunks found**: the API returns a safe fallback answer and `citations=[]`. Try uploading more documents or increasing `top_k`.
