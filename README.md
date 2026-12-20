<<<<<<< HEAD
# RAG-inital
=======
# Build guide

## Project choices to preserve

The instructions below follow the code in this repository rather than replacing it with a different default stack:

- Python `>=3.13`, managed with `uv` (`pyproject.toml` and `uv.lock`).
- FastAPI, served with Uvicorn. The current app has `GET /health_check`; ingestion, search, and answer routes are not implemented yet.
- ChromaDB with `PersistentClient`, storing data under `./chromadb_data`.
- Local Sentence Transformers model `all-MiniLM-L6-v2`. It returns 384-dimensional vectors.
- OpenAI Chat Completions, currently using `gpt-4o-mini`.
- Text and PDF input (`.txt` and `.pdf`), followed by cleaning, overlapping character-based chunks, embedding, indexing, retrieval, prompt construction, and generation.

This project does **not** currently use PostgreSQL, pgvector, SQLAlchemy, or Alembic. The database, session, and migration steps below explain the equivalent Chroma choice; do not install or configure the relational stack unless you intentionally replace Chroma. Existing checks under `app/test/` are executable scripts, not pytest tests.

## 1. Create the project and initialize `uv`

In an empty directory, run:

```bash
mkdir rag
cd rag
uv init --bare
```

Use Python 3.13 or newer, as required by the current `pyproject.toml`. For this repository, start from its existing `pyproject.toml` and `uv.lock` instead of reinitializing:

```bash
cd /path/to/RAG-Practice/rag
uv sync
```

Verify `uv --version`, `uv python find 3.13`, and `uv run python --version` succeed. Do not proceed until `uv` can create or synchronize the project environment.

## 2. Install only the dependencies this implementation uses

For a new project using the same stack:

```bash
uv add fastapi uvicorn chromadb sentence-transformers pypdf openai pydantic-settings python-dotenv
```

These are the current runtime integrations: FastAPI/Uvicorn serve HTTP, Chroma persists vectors locally, Sentence Transformers embeds text locally, `pypdf` extracts PDF text, OpenAI generates answers, and Pydantic Settings reads configuration. `pathlib` is part of Python's standard library and does not need a package dependency.

Add these only when implementing the corresponding feature:

```bash
uv add --dev pytest httpx
uv add python-multipart
```

`pytest` and HTTPX are for automated tests and FastAPI's `TestClient`; `python-multipart` is needed for `UploadFile` form uploads. This app has no SQLAlchemy/PostgreSQL/Alembic dependency because it uses Chroma. Commit the updated `pyproject.toml` and `uv.lock` when dependencies intentionally change.

Verify `uv run python -c "import fastapi, chromadb, sentence_transformers, pypdf, openai"` completes successfully. Continue only when imports resolve in the project environment.

## 3. Create the folders, environment files, and ignore rules

Keep the current import package name `app`:

```bash
mkdir -p app/{core,ingestion,retrieval,services,vector_store,api,test}
touch app/__init__.py app/core/__init__.py app/ingestion/__init__.py
touch app/retrieval/__init__.py app/services/__init__.py
touch app/vector_store/__init__.py app/api/__init__.py app/test/__init__.py
```

Create `.env.example` with names and safe defaults only:

```dotenv
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4o-mini
EMBEDDING_PROVIDER=sentence-transformers
EMBEDDING_MODEL=all-MiniLM-L6-v2
CHROMA_PATH=./chromadb_data
CHROMA_COLLECTION=documents_minilm_l6_v2
CHUNK_SIZE=500
CHUNK_OVERLAP=100
DEFAULT_TOP_K=3
MAX_UPLOAD_BYTES=10485760
```

Copy it to `.env` for local work and put the real OpenAI key only in `.env`:

```bash
cp .env.example .env
```

Use these ignore rules (the current `.gitignore` ignores `.env`, but its Chroma directory entry is `chroma_data`; the code actually writes to `chromadb_data`):

```gitignore
.env
.venv/
__pycache__/
*.py[cod]
*.egg-info/
build/
dist/
chromadb_data/
.pytest_cache/
.coverage
htmlcov/
```

Verify `git check-ignore .env chromadb_data/` reports both paths as ignored. Never put a working API key in `.env.example`, source files, command history, or test output.

## 4. Put validated configuration in one settings module

Create `app/core/config.py`. Use the actual setting names consumed by the existing OpenAI service, and add settings for the real embedding, Chroma, and chunking choices:

```python
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    OPENAI_API_KEY: str
    OPENAI_MODEL: str = "gpt-4o-mini"
    LLM_PROVIDER: str = "openai"
    EMBEDDING_PROVIDER: str = "sentence-transformers"
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    CHROMA_PATH: str = "./chromadb_data"
    CHROMA_COLLECTION: str = "documents_minilm_l6_v2"
    CHUNK_SIZE: int = Field(default=500, gt=0)
    CHUNK_OVERLAP: int = Field(default=100, ge=0)
    DEFAULT_TOP_K: int = Field(default=3, gt=0)
    MAX_UPLOAD_BYTES: int = Field(default=10 * 1024 * 1024, gt=0)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()

if settings.CHUNK_OVERLAP >= settings.CHUNK_SIZE:
    raise ValueError("CHUNK_OVERLAP must be smaller than CHUNK_SIZE")

if settings.EMBEDDING_PROVIDER != "sentence-transformers":
    raise ValueError(
        f"Unsupported embedding provider: {settings.EMBEDDING_PROVIDER}"
    )

if settings.LLM_PROVIDER != "openai":
    raise ValueError(f"Unsupported LLM provider: {settings.LLM_PROVIDER}")
```

The current settings class is in `app/core/__init__.py`, while `app/services/llm.py` imports `app.core.config`. Move the class to `config.py` and keep `__init__.py` empty, or change all imports to one location; do not leave two competing settings definitions. Only the OpenAI LLM provider and local Sentence Transformers embedder exist today. Provider settings above are explicit validation, not a claim that other providers are supported.

Verify configuration from the project root with a non-secret setting:

```bash
uv run python -c "from app.core.config import settings; print(settings.OPENAI_MODEL, settings.EMBEDDING_MODEL)"
```

It should print `gpt-4o-mini all-MiniLM-L6-v2`. Missing `OPENAI_API_KEY` should fail clearly when settings are loaded; configure it before proceeding.

## 5. Create and run the FastAPI entry point

Use `app/main.py` as the ASGI entry point. The current project already defines `create_App()` and `GET /health_check`; for conventional naming, implement it as:

```python
from fastapi import FastAPI


def create_app() -> FastAPI:
    app = FastAPI(title="RAG Pipeline", version="1.0.0")

    @app.get("/health_check", tags=["health"])
    async def health_check() -> dict[str, str]:
        return {"status": "healthy"}

    return app


app = create_app()
```

Run it from the project root:

```bash
uv run uvicorn app.main:app --reload
```

In a second terminal, verify:

```bash
curl -i http://127.0.0.1:8000/health_check
curl -I http://127.0.0.1:8000/docs
```

The first request should return HTTP 200 and `{"status":"healthy"}`; `/docs` should return HTTP 200 and show Swagger UI. Do not proceed until the import path and health endpoint work.

## 6. Initialize the vector database used by this project

There is no PostgreSQL server or `vector` extension to create for the current implementation. `ChromaDB.connect()` opens `chromadb.PersistentClient(path="./chromadb_data")` and creates or opens a named collection. Configure the path and collection from settings instead of duplicating literals:

```python
import chromadb
from app.core.config import settings

client = chromadb.PersistentClient(path=settings.CHROMA_PATH)
collection = client.get_or_create_collection(
    name=settings.CHROMA_COLLECTION,
    metadata={"hnsw:space": "cosine"},
)
```

Run from the repository root so the relative default path is predictable. The collection uses cosine distance and the selected embedding model's 384 dimensions; Chroma fixes a collection's vector dimension from its first inserted vector. Keep 3D dummy vectors in a separate test collection, never in the application collection.

Verify `chromadb_data/` appears after connection and inspect `collection.name` and `collection.metadata`. If an existing collection was initialized with a different vector width, use a new collection name or deliberately migrate/rebuild its data; do not delete the persisted database as a routine fix.

## 7. Use the Chroma lifecycle instead of a SQLAlchemy request session

The current vector-store abstraction is `BaseVectorStore` in `app/vector_store/base.py`. Keep one connected Chroma client/collection for the application process, initialize it at application startup, and close/release it during shutdown if the selected Chroma client version exposes a close method. Do not instantiate a new persistent client for every request.

There is no relational session dependency to add to FastAPI. If the project is intentionally changed to PostgreSQL in a later task, implement a SQLAlchemy 2.x `Engine`, `sessionmaker`, and request dependency as a separate backend design; do not make a fake SQLAlchemy session wrap Chroma.

The relational terms mean different things: an **engine** owns database connectivity and creates connections; its **connection pool** reuses those connections; a **session factory** creates ORM sessions; a **session** tracks ORM work and transaction state; a **request dependency** yields one session for the request, commits only at the chosen service boundary, rolls back on failure, and always closes it. None is needed for the current embedded Chroma store.

Verify a startup-created Chroma store can be reused by an ingestion smoke test and a retrieval smoke test. Both must open the same path and collection.

## 8. Represent documents, chunks, vectors, and ingestion metadata

For this implementation, Chroma stores chunk text, its vector, and scalar metadata together; it does not create SQLAlchemy tables for documents or jobs. The current metadata generator already writes `document_id`, `source`, `file_path`, `chunk_id`, and `chunk_index`. Keep this metadata shape stable because filtering and citations depend on it.

The model contract is:

```text
document: source name/path + ingestion identifier
chunk: chunk_id + text + chunk_index + document_id
embedding: one 384-float vector for each chunk
ingestion/job state: not currently persisted; add explicit metadata/status only if asynchronous jobs are introduced
```

Check the selected model rather than guessing dimensions:

```python
dimension = embedder.model.get_sentence_embedding_dimension()
assert dimension == 384
```

Verify every embedding has length 384 before writing, and ensure the query embedder uses the exact same model. Do not mix embedding models or dimensions within a collection.

## 9. Handle schema evolution without inventing migrations

Alembic migrations and `Base.metadata` are not applicable to Chroma collections. `get_or_create_collection()` creates the collection automatically; it is not a schema migration system. Record metadata changes and collection/model changes as intentional data migrations, and use a new collection plus controlled reindex when the embedding model or vector width changes.

If PostgreSQL is deliberately adopted in another change, then use SQLAlchemy 2.x models, Alembic migrations, and `CREATE EXTENSION vector` in the migration/database setup. Generate a migration, inspect it, and apply it before deployment. `Base.metadata.create_all()` is suitable only for disposable tests or prototypes, not production schema evolution. Those relational steps should not be run against this Chroma project.

Verify the collection's name, cosine-space metadata, and sample vector dimension before indexing. A mismatch should fail visibly rather than silently creating a new collection with a different contract.

## 10. Define Pydantic v2 request and response schemas

Add `app/api/schemas.py` for HTTP contracts. Keep source fields explicit and validate query lengths and `top_k`:

```python
from pydantic import BaseModel, Field


class SearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=4000)
    top_k: int = Field(default=3, ge=1, le=20)
    source: str | None = None


class Source(BaseModel):
    document_id: str
    chunk_id: str
    source: str
    chunk_index: int = Field(ge=0)
    text: str
    distance: float


class SearchResponse(BaseModel):
    query: str
    results: list[Source]


class AnswerRequest(SearchRequest):
    pass


class AnswerResponse(BaseModel):
    question: str
    answer: str
    sources: list[Source]


class IngestResponse(BaseModel):
    document_id: str
    source: str
    chunks_indexed: int = Field(ge=0)
```

An ingestion request uses multipart `UploadFile` rather than a JSON path from the server filesystem. Never accept arbitrary server-local paths from an HTTP client. Verify invalid empty queries and out-of-range `top_k` values produce HTTP 422 through FastAPI validation before adding business logic.

## 11. Load and parse supported document formats

The existing pipeline supports `.txt` and `.pdf`. `DocumentLoader.load()` raises `FileNotFoundError` for a missing path and `ValueError` for an unsupported extension; `DocumentParser.parse()` decodes text as UTF-8, extracts PDF page text with `pypdf`, and raises `ValueError` when no extractable text remains.

Keep those errors explicit. Map unsupported formats to HTTP 415, unreadable/invalid documents to HTTP 422, and unexpected parser failures to a logged HTTP 500. Do not catch all exceptions and return an empty document.

For a future upload route, read bounded bytes and create the existing `LoadedDocument` shape instead of trusting a client path:

```python
from pathlib import Path
from app.ingestion.loader import LoadedDocument


def loaded_upload(filename: str, content: bytes) -> LoadedDocument:
    safe_name = Path(filename).name
    file_type = Path(safe_name).suffix.lower()
    if file_type not in {".txt", ".pdf"}:
        raise ValueError(f"Unsupported file type: {file_type}")
    return LoadedDocument(
        file_name=safe_name,
        file_path=f"uploads/{safe_name}",
        file_type=file_type,
        content=content,
    )
```

Verify with `uv run python -m app.test.test_loader` and `uv run python -m app.test.test_parser`. Test a valid text file, a valid PDF, a missing path, an unsupported suffix, invalid UTF-8, a malformed PDF, and a textless PDF. Continue only when each failure is reported rather than silently indexed.

## 12. Normalize and chunk text

`DocumentCleaner` normalizes line endings, removes control characters, collapses excess spaces and blank lines, and trims the result. `DocumentChunker` uses character counts, not tokenizer tokens. The class defaults are 500 characters with 100 characters of overlap; existing smoke scripts use 100 and 20.

Read configuration in the service and pass it into the chunker:

```python
chunker = DocumentChunker(
    chunk_size=settings.CHUNK_SIZE,
    chunk_overlap=settings.CHUNK_OVERLAP,
)
chunks = chunker.chunk(cleaner.clean(parsed))
```

Overlap preserves context across boundaries; increase it when answers need neighboring context, but keep it smaller than chunk size or the chunker correctly rejects the configuration. Larger chunks preserve more context but can reduce retrieval precision and consume more prompt tokens. Character sizes are a starting point; evaluate on representative questions and switch to tokenizer-based limits only as a deliberate implementation change.

For a sample text of 1,200 characters, size 500 and overlap 100 advances by 400 characters and should yield 3 chunks (the last may be shorter). Verify the first and second chunks overlap by 100 source characters, chunk IDs are unique, and every chunk is non-empty:

```bash
uv run python -m app.test.test_chunks
```

Inspect the sample output and check boundaries; do not rely only on a printed chunk count.

## 13. Generate embeddings through the existing embedder

`DocumentEmbedder` wraps `SentenceTransformer("all-MiniLM-L6-v2")` and normalizes vectors. `embed()` produces one vector per chunk; `embed_query()` uses the same model for retrieval. Preserve this single model path for both document and query embedding.

Load the configured model and use bounded batches for large inputs. Sentence Transformers can encode a batch using its `batch_size` option:

```python
vectors = model.encode(
    texts,
    batch_size=32,
    convert_to_numpy=True,
    normalize_embeddings=True,
)
```

Batch size 32 is a starting point, not a guarantee for every machine. For a remote embedding provider, use that provider's documented batch and token limits, retry only transient errors with bounded backoff, and surface exhausted failures. Do not log request secrets or substitute zero vectors on errors. Keep API keys in settings/environment variables; this local embedding model does not require an API key.

Verify:

```bash
uv run python -m app.test.test_embedder
```

The script should show one embedding per chunk and dimension 384. Also test empty input returns an empty list and an empty query is rejected.

## 14. Persist chunks and embeddings with stable identity

`DocumentIndexer.index()` verifies that chunks, embeddings, and metadata have equal lengths, then calls Chroma `upsert`. This is the persistence boundary: finish parsing, cleaning, chunking, and embedding before writing a batch. If any earlier stage fails, write nothing. Chroma is not a SQL transaction; do not claim that deletes and inserts across multiple calls are atomic.

The current chunk IDs are based on `file_name` and index (`sample.txt_0`). That collides when two documents share a name and can leave stale tail chunks when a shorter version is re-ingested. Before multi-document use, namespace IDs with a stable source/document identifier and content version, for example:

```python
import hashlib

content_hash = hashlib.sha256(cleaned.text.encode("utf-8")).hexdigest()
document_id = hashlib.sha256(
    f"{source_key}:{content_hash}".encode("utf-8")
).hexdigest()
chunk_id = f"{document_id}_{chunk_index}"
```

Use the same `document_id` in every chunk's metadata. An unchanged re-ingestion then upserts the same IDs; changed content gets new IDs and can be retired deliberately after successful indexing. Decide and document retention before deleting old versions. If an embedding or upsert fails, surface the failure and do not report the document as indexed.

Verify equal list lengths, unique IDs, 384 vector width, and metadata containing `document_id`, `source`, `chunk_id`, and `chunk_index`. Run `uv run python -m app.test.test_indexer`; a repeat run should not produce a dimension error or cross-write the separate 3D smoke-test collection.

## 15. Retrieve by cosine similarity

The Chroma collection is configured with `{"hnsw:space": "cosine"}`. Its `distance` field is cosine distance (lower is closer), not a similarity percentage. The current retriever embeds the query and calls `similarity_search(query_embedding, top_k)`. Validate non-empty queries and positive `top_k`; cap API `top_k` to a reasonable maximum.

To support a source filter, pass it through `DocumentRetriever` into Chroma's `where` argument:

```python
results = collection.query(
    query_embeddings=[query_embedding],
    n_results=top_k,
    where={"source": {"$eq": source}} if source else None,
)
```

Keep filters limited to metadata fields written during indexing. Chroma returns fewer than `top_k` results when fewer matching chunks exist; an empty result list is a valid outcome. Verify a known query with:

```bash
uv run python -m app.test.test_retriever
```

Use the sample file and query `"What is Python?"`; confirm the retrieved document text and source metadata are relevant and inspect distances. Do not assert exact floating-point distances across model/library versions.

## 16. Construct bounded context with source identifiers

`PromptBuilder` currently concatenates retrieved chunk text and the question, but does not add citation labels or enforce a context budget. Update it so every selected chunk gets a stable label tied to its metadata:

```text
[S1] document_id=<id> chunk_id=<id> source=<name>
<chunk text>
```

Include those source IDs in the prompt instruction: answer only from the context and cite claims as `[S1]`; if the context does not support an answer, say so. Build context in retrieval order, stopping before a configured budget. Prefer the selected LLM's tokenizer; if it is not available, use a conservative character cap and state that it is approximate. Never truncate a chunk in the middle without preserving its source label.

Verify a prompt-building unit test checks that all included text has its source label, the question appears once, the context is within budget, and later chunks are excluded when they exceed the budget.

## 17. Call the configured LLM and report provider failures

`LLMService` currently uses `OpenAI(api_key=settings.OPENAI_API_KEY)` and `settings.OPENAI_MODEL` with Chat Completions. Add a finite timeout and bounded SDK retries when constructing the client:

```python
from openai import OpenAI
from app.core.config import settings

client = OpenAI(
    api_key=settings.OPENAI_API_KEY,
    timeout=30.0,
    max_retries=2,
)
```

Keep the prompt/context builder separate from the provider call so both can be tested independently. Treat timeout, rate limit, authentication, and provider errors as failures: log safe diagnostic details, return an appropriate API error, and do not return a fabricated answer. Reject an empty model response rather than pretending generation succeeded. Do not make an LLM call when retrieval is empty; the existing `RAGPipeline.ask()` already returns an explicit “couldn't find relevant information” response with no sources for that case.

Verify provider behavior with a mocked OpenAI client: successful text is returned, empty content raises a controlled error, and provider exceptions are propagated/mapped without exposing the API key. A live generation check requires a valid local `.env` key and may incur provider cost; do not use a secret in test fixtures.

## 18. Keep ingestion, retrieval, prompting, and generation in separate services

Preserve the current separation: `app/ingestion/` loads and transforms input; `app/retrieval/retriever.py` embeds a query and fetches chunks; `app/services/prompt.py` constructs context; `app/services/llm.py` calls OpenAI; `app/services/rag_pipeline.py` composes retrieval, prompt, and generation.

Add `app/services/ingestion.py` as the orchestration boundary for upload ingestion. It should accept validated bytes and a safe filename, call loader/parser/cleaner/chunker/embedder/metadata/indexer in order, and return the actual document ID and indexed chunk count. Do not put parsing, Chroma calls, or OpenAI calls directly in router functions.

Verify each service with unit tests and fake dependencies before wiring HTTP routes. A failed stage must stop the chain; in particular, no document should be indexed if parsing or embedding fails.

## 19. Add ingestion, search, and answer routes

Only the health route exists in the current `app/main.py`. Add `app/api/routes.py` with an `APIRouter(prefix="/api/v1")`; expose:

```text
POST /api/v1/documents       multipart file upload -> IngestResponse
POST /api/v1/search          SearchRequest         -> SearchResponse
POST /api/v1/answers         AnswerRequest         -> AnswerResponse
```

Use `Request.app.state` to access startup-initialized services. Router functions should validate transport input, call the corresponding service, and translate known failures to HTTP responses. For upload, check the extension and read at most `MAX_UPLOAD_BYTES + 1`; reject oversized input with HTTP 413, unsupported formats with HTTP 415, and parse/validation failures with HTTP 422. Do not accept a filesystem path from a client.

The service response must include metadata for every retrieved source. For zero search results, return `{"query": ..., "results": []}`. For zero answer context, return an explicit no-support answer and an empty `sources` list without calling OpenAI. For provider failures, return a failure status instead of a success-shaped empty answer.

Verify each route using HTTPX/TestClient with fake services before connecting real Chroma or OpenAI.

## 20. Enforce request limits and make the security choice explicit

Apply Pydantic constraints to queries and `top_k`, restrict uploads to `.txt` and `.pdf`, and cap upload bytes before parsing. Also cap the number of chunks sent to the model through the context budget. Return 413 for size violations, 415 for unsupported media, 422 for invalid request/document content, and 502/503 for upstream provider failures as appropriate.

The current project has no authentication or authorization. If it is deployed beyond a trusted local environment, add an authentication dependency and authorize document ingestion/search by tenant or user before exposing these routes. Do not imply that the health endpoint or an API key for OpenAI authenticates callers. Verify unauthorized requests are rejected and cross-tenant filters cannot return another tenant's chunks before enabling multi-user access.

## 21. Register routers once and inspect OpenAPI

In `app/main.py`, include the router exactly once:

```python
from app.api.routes import router

app.include_router(router)
```

Initialize the shared Chroma client, embedder, retriever, prompt builder, LLM service, and ingestion service once in a FastAPI lifespan handler; put references on `app.state`. Ensure startup errors are visible and prevent the application from reporting ready when Chroma or required settings cannot initialize.

Start Uvicorn, open `http://127.0.0.1:8000/docs`, and inspect the OpenAPI paths and schemas. Verify exactly one health path plus the three `/api/v1/...` paths, multipart file input on ingestion, bounded `top_k`, and the declared response models. Do not proceed until those paths match the routes and their request/response schemas.

## 22. Add isolated automated tests

The existing `app/test/test_*.py` modules are manual scripts with `main()` functions. They are useful smoke checks but are not collected as pytest tests. Add a separate `tests/` tree and install `pytest`/`httpx` from step 2. For Chroma tests, use a temporary persistent path so tests do not alter real `chromadb_data`:

```python
import chromadb
import pytest


@pytest.fixture
def collection(tmp_path):
    client = chromadb.PersistentClient(path=str(tmp_path / "chroma"))
    return client.get_or_create_collection(
        "test",
        metadata={"hnsw:space": "cosine"},
    )
```

Cover text/PDF parsing and parse errors; normalization and chunk boundaries; embedding output shape with a mocked model; indexer length/ID/dimension errors; retrieval ranking and metadata filters; prompt budget and citation-label inclusion; no-result behavior; OpenAI success, empty response, timeout, and rate-limit paths; API schema validation, upload limits, provider errors, and authorization if enabled.

Use a fake embedder/vector store/LLM in API tests so ordinary tests need no OpenAI key, network access, model download, or persistent production data. Verify each fixture uses its temporary directory and teardown releases any client resources.

## 23. Run tests and troubleshoot by subsystem

Run automated tests first, then the existing smoke scripts:

```bash
uv run pytest -q
uv run python -m app.test.test_loader
uv run python -m app.test.test_parser
uv run python -m app.test.test_chunks
uv run python -m app.test.test_embedder
uv run python -m app.test.test_indexer
uv run python -m app.test.test_retriever
uv run python -m app.test.test_rag
```

The smoke scripts can download a Sentence Transformers model or call OpenAI; check each script before running it and ensure the required credentials/connectivity are available. No tests or commands are claimed to have been run as part of this guide.

Troubleshoot from the exact failing stage:

- **Chroma path or permission error:** run from the project root, check write permissions on `CHROMA_PATH`, and confirm no other process is modifying the same local store.
- **Chroma dimension mismatch:** print the model dimension and vector lengths; verify ingestion and query use the same model and collection. Use a new collection name for a new dimension; do not put 3-element test vectors in the 384-dimensional collection.
- **No retrieval results:** first inspect collection count and inserted metadata, then test the exact sample query; confirm the query vector uses the same model and `top_k > 0`.
- **PDF parse error or blank extraction:** validate the file, check whether it is image-only (OCR is not implemented), and report a parse failure rather than indexing empty content.
- **Embedding download/provider failure:** check model name, network/cache access, and batch size. Surface model load/encode failures; do not replace them with dummy vectors.
- **OpenAI authentication/rate-limit/timeout:** check `OPENAI_API_KEY` is present without printing it, verify model access, and apply finite timeout/retry behavior. Do not retry validation/authentication failures indefinitely.
- **FastAPI import or route error:** run Uvicorn from the project root and use `app.main:app`; check router registration and ensure `python-multipart` is installed for `UploadFile`.
- **Settings import error:** keep settings in `app/core/config.py` and align every import; the existing repository currently defines them in `app/core/__init__.py` but `LLMService` imports `app.core.config`.
- **Migration/pgvector error:** this application has no PostgreSQL or Alembic migration. Do not run PostgreSQL migration commands; if changing backends, implement and test that migration as a separate change.

Continue only when automated tests pass and each stage's smoke check produces the expected result without mutating production data.

## 24. Final folder structure and chronological checklist

The current code is shown below; `*` marks files/directories to add while implementing the API and automated tests in this guide.

```text
rag/
├── .env                         # local secrets; ignored
├── .env.example                 # safe configuration names/defaults
├── .gitignore
├── README.md
├── pyproject.toml
├── uv.lock
├── chromadb_data/               # local persistent vectors; ignored
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── core/
│   │   ├── __init__.py
│   │   └── config.py
│   ├── api/                     # *
│   │   ├── __init__.py
│   │   ├── routes.py            # *
│   │   └── schemas.py           # *
│   ├── ingestion/
│   │   ├── __init__.py
│   │   ├── loader.py
│   │   ├── parser.py
│   │   ├── cleaner.py
│   │   ├── chunker.py
│   │   ├── embedder.py
│   │   ├── metadata.py
│   │   └── indexer.py
│   ├── retrieval/
│   │   ├── __init__.py
│   │   └── retriever.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── ingestion.py         # *
│   │   ├── prompt.py
│   │   ├── llm.py
│   │   └── rag_pipeline.py
│   ├── vector_store/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── chroma.py
│   │   └── factory.py
│   └── test/                    # existing executable smoke scripts
└── tests/                       # * pytest tests
    ├── conftest.py              # *
    ├── test_ingestion.py        # *
    ├── test_retrieval.py        # *
    └── test_api.py              # *
```

Chronological completion checklist:

1. Initialize/sync `uv` and install only the runtime and test dependencies needed.
2. Add ignored secrets and Chroma data paths; validate settings and provider/model names.
3. Start FastAPI and verify health and docs before adding business routes.
4. Initialize one persistent Chroma collection with cosine distance and confirm 384D vectors.
5. Implement and verify loading, parsing, cleaning, chunking, embedding, and stable-ID indexing in that order.
6. Verify filtered retrieval, labeled/budgeted context, and generation as separate testable stages.
7. Add bounded API schemas/routes, upload limits, and authentication if deployment requires it.
8. Run isolated pytest coverage and smoke scripts; check OpenAPI and ensure no secrets or local database files are tracked.
>>>>>>> 17e760c (inital commit)
