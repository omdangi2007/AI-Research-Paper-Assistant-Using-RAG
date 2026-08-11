# ResearchRAG

> A research-paper intelligence workspace for asking grounded questions, exploring evidence, extracting structured findings, and comparing papers side by side.

ResearchRAG turns a local library of PDF papers into a searchable, citation-aware research assistant. Upload papers through the web interface, ask questions in natural language, inspect the retrieved evidence, generate structured paper analyses, and compare up to five papers at once.

## Highlights

- **PDF-first research library** — validates, extracts, chunks, indexes, and deduplicates uploaded papers.
- **Hybrid retrieval** — combines local vector similarity and BM25 keyword search, with configurable weighting.
- **Grounded chat with citations** — answers include page-level source markers and the retrieved evidence behind them.
- **Paper intelligence** — produces structured summaries covering problem, methods, datasets, models, metrics, results, limitations, and future work.
- **Cross-paper comparison** — creates an evidence-linked comparison table for two to five selected papers.
- **Evaluation workflow** — run a labelled question set and persist retrieval precision/recall, faithfulness, citation accuracy, and latency metrics.
- **Useful local defaults** — runs in demo mode with local embeddings and SQLite; Mistral services can be enabled when credentials are available.

## Architecture

```text
React + Vite client
        │
        ▼
FastAPI service ──► SQLite metadata store
        │                    │
        ├──► PDF extraction & semantic chunking
        ├──► Hybrid retrieval (FAISS + BM25)
        ├──► RAG pipeline & citation validation
        └──► Analysis, comparison & evaluation services
```

## Quick start

### Prerequisites

- Python 3.10 or newer
- Node.js 18 or newer
- npm

### 1. Clone and configure

```bash
git clone https://github.com/<your-username>/research-rag.git
cd research-rag

python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt

cp .env.example .env
cd frontend && npm install && cd ..
```

The provided configuration uses local embeddings and `DEMO_MODE=true`, so a Mistral key is not needed to explore the application.

### 2. Run the application

Start the API in one terminal:

```bash
source .venv/bin/activate
make backend
```

Start the client in another:

```bash
cd frontend
npm run dev
```

Open the URL printed by Vite (normally [http://localhost:5173](http://localhost:5173)). The API documentation is available at [http://localhost:8000/docs](http://localhost:8000/docs).

## Configuration

Copy `.env.example` to `.env` and adjust values as needed. Secrets remain local because `.env` is ignored by Git.

| Variable | Default | Purpose |
| --- | --- | --- |
| `DEMO_MODE` | `true` | Uses local/demo answer generation when enabled. |
| `EMBEDDING_PROVIDER` | `local` | Embedding backend: `local` or `mistral`. |
| `MISTRAL_API_KEY` | — | Required for Mistral-backed features. |
| `MISTRAL_CHAT_MODEL` | — | Mistral chat model identifier. |
| `MISTRAL_EMBEDDING_MODEL` | — | Mistral embedding model identifier. |
| `MISTRAL_OCR_MODEL` | — | Optional Mistral OCR model identifier. |
| `OCR_PROVIDER` | `none` | OCR provider selection. |
| `CHUNK_SIZE` / `CHUNK_OVERLAP` | `1200` / `180` | PDF chunking controls. |
| `TOP_K` / `RERANK_TOP_K` | `8` / `5` | Retrieval result limits. |
| `HYBRID_ALPHA` | `0.7` | Semantic-vs-keyword retrieval balance. |

## API overview

All endpoints are prefixed with `/api`.

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/health` | Service status and active demo mode. |
| `POST` | `/documents/upload` | Upload and index a PDF. |
| `GET` | `/documents` | List the research library. |
| `GET` | `/documents/{document_id}` | Inspect a paper and its chunks. |
| `POST` | `/search` | Search indexed paper content. |
| `POST` | `/chat` | Ask a grounded, citation-backed question. |
| `POST` | `/papers/{document_id}/summarize` | Generate a structured paper summary. |
| `POST` | `/papers/{document_id}/extract` | Extract structured research information. |
| `POST` | `/papers/compare` | Compare two to five papers. |
| `GET` | `/evaluation` | Retrieve the latest evaluation run. |

## Evaluation

Add labelled cases to `data/evaluation/questions.json`, then run:

```bash
source .venv/bin/activate
python scripts/evaluate_rag.py
```

The command stores the latest results in the application database and reports aggregate retrieval, grounding, citation, and latency metrics.

## Development

```bash
# Backend tests
make test

# Compile-check backend code
make lint

# Build the production frontend
cd frontend && npm run build
```

Local PDFs, vector indexes, processed files, SQLite databases, virtual environments, and frontend dependencies are excluded from version control. The repository keeps only placeholder files for the runtime data directories.

## Project layout

```text
backend/             FastAPI application, RAG pipeline, retrieval, tests
frontend/            React + Vite research workspace
data/evaluation/     Labelled evaluation questions and sample-paper notes
data/uploads/        Runtime PDF uploads (ignored)
data/processed/      Runtime extracted artifacts (ignored)
data/vectorstore/    Runtime vector index (ignored)
scripts/             Evaluation command-line utilities
```

## License

No license has been specified yet. Add a license file before distributing or accepting contributions.
