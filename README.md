# ResearchRAG

<p align="center">
  <strong>Evidence-first intelligence for research papers.</strong><br />
  Upload PDFs, ask grounded questions, inspect citations, extract findings, and compare research—all in one local workspace.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/backend-FastAPI-009688?logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/frontend-React-61DAFB?logo=react&logoColor=white" alt="React" />
  <img src="https://img.shields.io/badge/retrieval-FAISS%20%2B%20BM25-5B21B6" alt="FAISS and BM25" />
  <img src="https://img.shields.io/badge/database-SQLite-003B57?logo=sqlite&logoColor=white" alt="SQLite" />
</p>

---

## Why ResearchRAG?

Reading a paper is only the beginning. ResearchRAG helps turn a growing PDF library into an explainable research workspace: answers stay tied to retrieved evidence, citations resolve to paper pages, and analyses remain scoped to the selected documents.

| Ask | Understand | Compare | Evaluate |
| --- | --- | --- | --- |
| Ask natural-language questions across one paper or the full library. | Extract methods, datasets, metrics, results, limitations, and future work. | Compare 2–5 papers in a citation-linked table. | Measure retrieval quality, faithfulness, citation accuracy, and latency. |

## Key capabilities

- **Secure PDF ingestion** — checks file type, size, and PDF signature before storing, extracting, chunking, and indexing content.
- **Hybrid retrieval** — combines semantic similarity from FAISS with BM25 lexical search and configurable score weighting.
- **Grounded answers** — retrieves supporting chunks, assembles a bounded context, generates an answer, and validates its citations.
- **Traceable evidence** — returns document, page, excerpt, and retrieval scores alongside every answer.
- **Research analysis** — creates structured paper briefs covering problem, motivation, methodology, data, models, metrics, results, limitations, and future work.
- **Side-by-side comparison** — compares two to five selected papers without mixing their evidence.
- **Offline-friendly demo mode** — uses local embeddings and a local grounded response provider by default; Mistral can be enabled for hosted models and OCR.

## System design

```mermaid
flowchart LR
    U["Researcher"] --> UI["React + Vite workspace"]
    UI --> API["FastAPI API"]

    API --> ING["PDF ingestion"]
    ING --> EX["PyMuPDF extraction"]
    EX --> CH["Semantic chunker"]
    CH --> DB[("SQLite metadata")]
    CH --> IDX["Hybrid index"]
    IDX --> V["FAISS vectors"]
    IDX --> K["BM25 lexical index"]

    API --> RAG["RAG pipeline"]
    RAG --> IDX
    RAG --> CTX["Context builder"]
    CTX --> LLM["Local demo LLM or Mistral"]
    LLM --> CV["Citation validator"]
    CV --> UI

    API --> ANA["Analysis + comparison"]
    ANA --> IDX
    API --> EVAL["Evaluation service"]
    EVAL --> DB
```

### Grounded-answer lifecycle

```mermaid
sequenceDiagram
    autonumber
    actor Researcher
    participant UI as Web workspace
    participant API as FastAPI
    participant RAG as RAG pipeline
    participant R as Hybrid retriever
    participant LLM as LLM provider

    Researcher->>UI: Ask a question
    UI->>API: POST /api/chat
    API->>RAG: Create or resume conversation
    RAG->>R: Rewrite query and retrieve evidence
    R->>RAG: Ranked FAISS + BM25 chunks
    RAG->>LLM: Bounded evidence context + question
    LLM->>RAG: Draft answer
    RAG->>RAG: Generate and validate citations
    RAG->>API: Answer, citations, evidence, latency
    API->>UI: Render a traceable response
```

## Quick start

### Prerequisites

- Python 3.10+
- Node.js 18+
- npm

### Install

```bash
git clone https://github.com/<your-username>/research-rag.git
cd research-rag

python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt

cp .env.example .env
cd frontend && npm install && cd ..
```

The default `.env` configuration runs locally with `DEMO_MODE=true` and `EMBEDDING_PROVIDER=local`; no API key is required for the demo path.

### Run

Start the API in one terminal:

```bash
source .venv/bin/activate
make backend
```

Start the client in another terminal:

```bash
cd frontend
npm run dev
```

Open [http://localhost:5173](http://localhost:5173). Interactive API documentation is available at [http://localhost:8000/docs](http://localhost:8000/docs).

## How to use it

```mermaid
flowchart LR
    A["1. Upload a PDF"] --> B["2. Review your library"]
    B --> C["3. Ask a question"]
    C --> D["4. Inspect citations and evidence"]
    D --> E["5. Analyze or compare papers"]
```

1. Upload one or more research PDFs from the **Library** panel.
2. Select a paper, or select up to five papers for cross-paper work.
3. Ask a question in the **Chat** panel. Enable **Debug pipeline** to see query routing, rewriting, and context.
4. Open the returned citations to inspect supporting pages and excerpts.
5. Use **Summarize**, **Extract**, or **Compare papers** to turn evidence into a research brief.

## API reference

Every route is available beneath `/api`.

| Method | Endpoint | What it does |
| --- | --- | --- |
| `GET` | `/health` | Reports API status and whether demo mode is active. |
| `POST` | `/documents/upload` | Validates, extracts, chunks, and indexes a PDF. |
| `GET` | `/documents` | Lists the indexed research library. |
| `GET` | `/documents/{document_id}` | Returns a paper and its chunks. |
| `POST` | `/search` | Searches chunks with hybrid retrieval. |
| `POST` | `/chat` | Produces a grounded answer with citations and evidence. |
| `POST` | `/papers/{document_id}/summarize` | Returns a structured evidence-backed summary. |
| `POST` | `/papers/{document_id}/extract` | Extracts structured research information. |
| `POST` | `/papers/compare` | Compares 2–5 selected papers. |
| `GET` | `/evaluation` | Returns the most recently persisted evaluation run. |

### Example: ask a question

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What evaluation metrics were used?",
    "document_ids": ["<document-id>"]
  }'
```

The response includes an answer, ordered citations, the evidence chunks retrieved, model metadata, and request latency.

## Configuration

Copy `.env.example` to `.env`. The `.env` file is ignored by Git, so keys remain local.

| Setting | Default | Description |
| --- | --- | --- |
| `DEMO_MODE` | `true` | Uses local, deterministic demo providers. |
| `EMBEDDING_PROVIDER` | `local` | Use `local` or `mistral` embeddings. |
| `MISTRAL_API_KEY` | — | Required when using Mistral-backed features. |
| `MISTRAL_CHAT_MODEL` | — | Chat model identifier for Mistral mode. |
| `MISTRAL_EMBEDDING_MODEL` | — | Embedding model identifier for Mistral mode. |
| `MISTRAL_OCR_MODEL` | — | Optional OCR model identifier. |
| `OCR_PROVIDER` | `none` | OCR provider selection. |
| `CHUNK_SIZE` / `CHUNK_OVERLAP` | `1200` / `180` | Chunking controls. |
| `TOP_K` / `RERANK_TOP_K` | `8` / `5` | Retrieval limits. |
| `HYBRID_ALPHA` | `0.7` | Semantic vs. lexical score balance. |
| `MAX_CONTEXT_TOKENS` | `6000` | Maximum evidence context passed to generation. |

## Evaluation

Use `data/evaluation/questions.json` to define labelled evaluation cases, then run:

```bash
source .venv/bin/activate
python scripts/evaluate_rag.py
```

The evaluator stores the latest run and reports these aggregate metrics:

| Metric | Meaning |
| --- | --- |
| Retrieval precision | Share of returned evidence that is relevant. |
| Retrieval recall | Share of expected evidence that was recovered. |
| Faithfulness | Whether answers stay supported by retrieved content. |
| Citation accuracy | Whether citations map to the intended evidence. |
| Average latency | Mean end-to-end response time. |

## Development

```bash
# Run backend tests
make test

# Compile-check the backend
make lint

# Build the frontend for production
cd frontend && npm run build
```

> **Note:** Run the backend commands from an activated Python virtual environment. The frontend build is independent of the backend runtime.

## Project structure

```text
research-rag/
├── backend/
│   ├── app/
│   │   ├── analysis/       Structured paper analysis and comparison
│   │   ├── api/            FastAPI routes
│   │   ├── db/             SQLAlchemy models and data access
│   │   ├── embeddings/     Local and Mistral embedding providers
│   │   ├── evaluation/     RAG metrics and evaluator
│   │   ├── ingestion/      PDF processing and chunking
│   │   ├── llm/            Local and Mistral chat providers
│   │   ├── rag/            Context, citations, memory, and orchestration
│   │   └── retrieval/      FAISS, BM25, and hybrid retrieval
│   └── tests/
├── frontend/               React + Vite application
├── data/                   Evaluation data and ignored runtime storage
├── scripts/                Evaluation command-line utilities
├── .env.example            Configuration template
└── Makefile                Common development commands
```

## Data and security notes

- Uploaded PDFs, extracted artifacts, vector indexes, and SQLite databases stay in `data/` and are excluded from source control.
- The upload endpoint rejects empty files, oversized files, non-PDF content types, and invalid PDF signatures.
- Existing uploads are deduplicated using a SHA-256 content hash.
- Keep `.env` private; it may contain provider credentials.

## License

No license has been specified yet. Add a `LICENSE` file before distributing the project or accepting outside contributions.
