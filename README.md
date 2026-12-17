# DocuMind

[![CI](https://github.com/naveen64221/documind/actions/workflows/ci.yml/badge.svg)](https://github.com/naveen64221/documind/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-FastAPI-009688)
![React](https://img.shields.io/badge/React-TypeScript-3178C6)
![Docker](https://img.shields.io/badge/Docker-ready-2496ED)

**Ask questions about your documents and get answers with citations.**
DocuMind is a full-stack Retrieval-Augmented Generation (RAG) app. Upload a PDF,
Markdown or text file, ask a question in plain English, and get an answer that uses
only your documents, with the exact source passages one click away. If the answer
is not in your documents, it says so instead of guessing.

![DocuMind screenshot](docs/images/screenshot.png)

## Features

- **Cited answers:** every claim links to the chunk it came from; click a source to read the original text
- **No made-up answers:** the model must answer only from retrieved sources or say "I don't know"
- **Upload in the browser:** .pdf, .md and .txt, with a live list of stored documents
- **Cost and speed visible:** token usage and response time shown for every answer
- **Tested and containerised:** 11 automated tests, Docker image, GitHub Actions CI on every push

## Architecture

```
                    ┌──────────────────────── Ingest (once per document) ────────────────────────┐
  Upload file ───▶  │ extract text ─▶ split into overlapping chunks ─▶ embed ─▶ store in ChromaDB │
                    └─────────────────────────────────────────────────────────────────────────────┘
                    ┌──────────────────────── Ask (every question) ──────────────────────────────┐
  Question ──────▶  │ embed question ─▶ find top-4 similar chunks ─▶ Claude answers from them    │ ─▶ answer + sources
                    └─────────────────────────────────────────────────────────────────────────────┘
```

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, TypeScript, Vite |
| Backend API | Python, FastAPI, Pydantic |
| Vector database | ChromaDB (local, persistent) |
| Embeddings | all-MiniLM-L6-v2 (runs locally, free) |
| LLM | Claude API (Anthropic) |
| Testing | pytest (unit + API tests) |
| DevOps | Docker, GitHub Actions |

## Design decisions

| Decision | Why |
|----------|-----|
| 800-character chunks with 150-character overlap | Small enough for precise search; overlap keeps sentences that cross a boundary findable |
| Local embedding model | No cost, no second API key, documents never leave the machine for search |
| Strict system prompt + citations | Prevents hallucination and lets users verify every answer |
| UI shows only the sources the answer cites | Avoids showing irrelevant retrieved chunks |
| Upsert by `file::chunk` id | Re-uploading a file replaces it instead of creating duplicates |
| API tests use fakes for the database and LLM | Tests run in about a second, offline and free, in CI |

## Problems solved during development

1. **Tests could not import the app** (`ModuleNotFoundError: app`). Added `pytest.ini` with `pythonpath = .`, which also fixed CI.
2. **A dependency upgrade broke embeddings.** `tokenizers` 1.0 removed a method ChromaDB calls. Found it in the stack trace and pinned `tokenizers<1.0`.
3. **Irrelevant sources shown under answers.** Retrieval always returns 4 chunks; the UI now parses `[n]` citations and shows only those.

## Run locally

**Requirements:** Python 3.12+, Node.js 20+, an [Anthropic API key](https://platform.claude.com)

**1. Backend**

```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp ../.env.example .env             # then add your API key to .env
python -m app.ingest ../docs        # load the sample document
uvicorn app.main:app --reload       # http://127.0.0.1:8000
```

**2. Frontend** (in a second terminal)

```bash
cd frontend
npm install
npm run dev                         # http://localhost:5173
```

Open http://localhost:5173 and try: *"When can engineers join on-call?"*

## Tests

```bash
cd backend && pytest -q
```

GitHub Actions runs three jobs on every push: backend tests, Docker build, and frontend build.

## API

| Method | Path         | Description                          |
|--------|--------------|--------------------------------------|
| GET    | `/health`    | Health check                         |
| POST   | `/ingest`    | Upload a .txt, .md or .pdf file      |
| GET    | `/documents` | List stored documents and chunk counts |
| POST   | `/ask`       | Ask a question; returns answer, sources, token usage and latency |

Interactive API docs: http://127.0.0.1:8000/docs

## Roadmap

- [ ] Evaluation suite (answer accuracy and citation checks) in CI
- [ ] Deploy to AWS with Terraform
- [ ] Streaming answers
- [ ] Multi-user document collections
