"""FastAPI server: upload documents and ask questions about them."""
import shutil
import tempfile
import time
from pathlib import Path

from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from . import rag
from .ingest import SUPPORTED, ingest_file, list_documents

app = FastAPI(title="DocuMind", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=1000)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ingest")
async def ingest(file: UploadFile):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in SUPPORTED:
        raise HTTPException(400, f"Supported types: {sorted(SUPPORTED)}")
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / Path(file.filename).name
        with path.open("wb") as out:
            shutil.copyfileobj(file.file, out)
        count = ingest_file(path)
    return {"file": file.filename, "chunks": count}


@app.get("/documents")
def documents():
    return list_documents()


@app.post("/ask")
def ask(q: Question):
    start = time.perf_counter()
    result = rag.answer(q.question)
    result["latency_ms"] = round((time.perf_counter() - start) * 1000)
    return result
