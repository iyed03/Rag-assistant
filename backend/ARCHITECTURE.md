# RAG AI Assistant – Backend Architecture

## High-Level Architecture

```
┌─────────────┐     ┌─────────────┐     ┌──────────────────────────────────────────┐
│   Angular   │────▶│   FastAPI   │────▶│  RAG Pipeline (LangChain)                │
│   Frontend  │     │   (API)     │     │  Retrieve → Generate                      │
└─────────────┘     └──────┬──────┘     └───────────────┬──────────────────────────┘
                           │                            │
                           │              ┌──────────────┼──────────────┐
                           │              ▼              ▼              ▼
                           │        Pinecone (vectors)  OpenAI (emb + LLM)  LangSmith (traces)
                           │
                           └───────────── config (.env)
```

- **API layer**: FastAPI routes and dependencies.
- **Services**: Optional; currently logic lives in routes and RAG pipeline.
- **RAG pipeline**: Orchestrates retrieval (Pinecone) and generation (OpenAI).
- **Config**: Single source of truth from `.env` via Pydantic Settings.

---

## Folder Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI app entry, CORS, LangSmith setup
│   ├── config/                    # Configuration
│   │   ├── __init__.py
│   │   └── settings.py            # Pydantic Settings, .env loading
│   ├── api/                       # HTTP API
│   │   ├── __init__.py
│   │   ├── dependencies.py       # get_rag_pipeline, etc.
│   │   └── routes/
│   │       ├── __init__.py       # Router aggregation
│   │       ├── chat.py           # POST /api/chat/ask
│   │       └── documents.py      # POST /api/documents/upload
│   ├── core/                      # Shared utilities (optional)
│   │   └── __init__.py
│   ├── models/                    # Request/response schemas
│   │   ├── __init__.py
│   │   └── schemas.py            # ChatRequest, ChatResponse, DocumentUploadResponse
│   └── rag/                       # RAG pipeline and building blocks
│       ├── __init__.py
│       ├── pipeline.py           # RAGPipeline: retrieve + generate
│       ├── loaders/              # Document loading (PDF, text)
│       │   ├── __init__.py
│       │   └── document_loader.py
│       ├── chunking/             # Text splitting
│       │   ├── __init__.py
│       │   └── text_splitter.py
│       ├── embeddings/           # OpenAI embeddings
│       │   ├── __init__.py
│       │   └── embedding_service.py
│       ├── vector_store/         # Pinecone
│       │   ├── __init__.py
│       │   └── pinecone_store.py
│       ├── retrieval/            # Top-k retrieval
│       │   ├── __init__.py
│       │   └── retriever.py
│       └── generation/           # LLM answer generation
│           ├── __init__.py
│           └── llm_generator.py
├── .env.example
├── requirements.txt
└── ARCHITECTURE.md               # This file
```

---

## Folder Responsibilities

| Folder | Purpose |
|--------|--------|
| **`app/`** | Root package; `main.py` is the only entry point. |
| **`config/`** | Centralized configuration. `settings.py` loads from `.env` and exposes a single `Settings` object. No secrets in code. |
| **`api/`** | HTTP surface. `routes/` define endpoints; `dependencies.py` provides injectable RAG pipeline and future deps. |
| **`core/`** | Shared helpers, logging, or security utilities. Kept minimal for a 7-day scope. |
| **`models/`** | Pydantic schemas for request/response. Keeps contracts in one place and enables validation and OpenAPI. |
| **`rag/`** | All RAG logic. **`pipeline.py`** orchestrates the flow; subpackages are single-responsibility modules. |
| **`rag/loaders`** | Load PDF and text files into LangChain `Document` objects (e.g. PyPDFLoader, TextLoader). |
| **`rag/chunking`** | Split documents into chunks (RecursiveCharacterTextSplitter) with configurable size/overlap. |
| **`rag/embeddings`** | OpenAI embedding model used for indexing and query encoding. |
| **`rag/vector_store`** | Pinecone: add documents (with embeddings) and run similarity search. |
| **`rag/retrieval`** | Retrieval API: given a query, return top-k relevant chunks from the vector store. |
| **`rag/generation`** | LLM (OpenAI) call with system + user prompt; formats context and returns the answer. |

---

## Main Entry File (summary)

- **`app/main.py`**: Creates FastAPI app, applies CORS, sets LangSmith env vars from config, includes `api_router`. Exposes `GET /health` and all `/api/*` routes (chat + documents).

Run locally:

```bash
cd backend
cp .env.example .env   # then fill in keys
uvicorn app.main:app --reload
```

---

## Required Dependencies (`requirements.txt`)

| Package | Role |
|---------|------|
| `fastapi`, `uvicorn[standard]` | API server |
| `pydantic`, `pydantic-settings` | Config and schemas |
| `langchain`, `langchain-core`, `langchain-community`, `langchain-openai`, `langchain-text-splitters`, `langchain-pinecone` | RAG and observability |
| `pypdf` | PDF loading |
| `pinecone-client` | Pinecone SDK (used by langchain-pinecone) |
| `python-multipart` | File uploads |

---

## Best Practices for Maintainability

1. **Single responsibility**  
   Each RAG subpackage does one thing (load, chunk, embed, store, retrieve, generate). Pipeline orchestrates only.

2. **Config in one place**  
   All env vars in `config/settings.py`. Use `get_settings()` (cached) everywhere; no scattered `os.getenv`.

3. **Dependency injection**  
   Use FastAPI `Depends(get_rag_pipeline)` so routes stay thin and pipeline is testable/mockable.

4. **Stable API contracts**  
   Pydantic models in `models/schemas.py` define request/response shapes and validation.

5. **Observability**  
   LangSmith env vars set in `main.py` from config; all LangChain calls are traced when enabled.

6. **Pinecone namespace**  
   Pipeline and store accept an optional `namespace` for multi-tenant or per-project indices without new indexes.

7. **Errors and validation**  
   FastAPI + Pydantic handle invalid input; use `HTTPException` for business rules (e.g. unsupported file type).

8. **Scaling later**  
   You can introduce a `services/` layer (e.g. `DocumentService`, `ChatService`) that use RAG pipeline and keep routes as thin adapters.

9. **.env**  
   Copy `.env.example` to `.env`, never commit `.env`; document all variables in `.env.example`.

10. **Health check**  
    `GET /health` for load balancers and simple uptime checks.
