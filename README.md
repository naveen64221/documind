# DocuMind

Ask questions about your own documents and get answers with citations.
DocuMind is a Retrieval-Augmented Generation (RAG) service built with Python,
FastAPI, ChromaDB and the Claude API.

> Status: Day 1 — backend API, chunking tests, Docker and CI.
> Coming next: React UI (Day 2), evaluation suite in CI and AWS deploy (Day 3).

## How it works

```
upload file ──> extract text ──> split into overlapping chunks ──> embed ──> ChromaDB
                                                                              │
question ──> embed ──> find top-k similar chunks ─────────────────────────────┘
                              │
                              └──> Claude answers using ONLY those chunks, citing [1], [2]
```

## Design decisions

- **Overlapping chunks (800 chars, 150 overlap):** a sentence that crosses a chunk
  boundary can still be found from either side.
- **Local embeddings (all-MiniLM-L6-v2 via ChromaDB):** free, fast, and no second API key.
- **"I don't know" rule in the prompt:** the model must refuse instead of guessing
  when the sources don't contain the answer.
- **Token usage returned on every answer:** makes cost visible from day one.

## Run locally

```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp ../.env.example .env        # then put your API key in .env
python -m app.ingest ../docs   # load the sample documents
uvicorn app.main:app --reload
```

Open http://localhost:8000/docs to try the API, or:

```bash
curl -X POST localhost:8000/ask -H "Content-Type: application/json" \
  -d '{"question": "When can engineers join on-call?"}'
```

## Run with Docker

```bash
docker build -t documind-backend ./backend
docker run -p 8000:8000 --env-file backend/.env -v documind-data:/data documind-backend
```

## Tests

```bash
cd backend && pytest -q
```

GitHub Actions runs the tests and the Docker build on every push.

## API

| Method | Path      | Description                       |
|--------|-----------|-----------------------------------|
| GET    | `/health` | Health check                      |
| POST   | `/ingest` | Upload a .txt, .md or .pdf file   |
| POST   | `/ask`    | Ask a question, get cited answer  |
