"""Load documents, chunk them and store them in ChromaDB.

ChromaDB's default embedding model (all-MiniLM-L6-v2) runs locally and is free,
so no embedding API key is needed.
"""
from pathlib import Path

import chromadb
from pypdf import PdfReader

from . import config
from .chunking import chunk_text

SUPPORTED = {".txt", ".md", ".pdf"}


def get_collection():
    client = chromadb.PersistentClient(path=config.CHROMA_DIR)
    return client.get_or_create_collection(config.COLLECTION_NAME)


def read_file(path: Path) -> str:
    if path.suffix.lower() == ".pdf":
        reader = PdfReader(str(path))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    return path.read_text(encoding="utf-8", errors="ignore")


def ingest_file(path: Path) -> int:
    """Chunk one file and upsert it. Returns the number of chunks stored."""
    if path.suffix.lower() not in SUPPORTED:
        raise ValueError(f"Unsupported file type: {path.suffix}")

    chunks = chunk_text(read_file(path), config.CHUNK_SIZE, config.CHUNK_OVERLAP)
    if not chunks:
        return 0

    ids = [f"{path.name}::{i}" for i in range(len(chunks))]
    metadatas = [{"source": path.name, "chunk": i} for i in range(len(chunks))]
    get_collection().upsert(ids=ids, documents=chunks, metadatas=metadatas)
    return len(chunks)


def list_documents() -> list[dict]:
    """Return every stored document with its number of chunks."""
    metadatas = get_collection().get(include=["metadatas"])["metadatas"] or []
    counts: dict[str, int] = {}
    for meta in metadatas:
        counts[meta["source"]] = counts.get(meta["source"], 0) + 1
    return [{"name": name, "chunks": n} for name, n in sorted(counts.items())]


def ingest_folder(folder: Path) -> dict[str, int]:
    return {
        p.name: ingest_file(p)
        for p in sorted(folder.iterdir())
        if p.is_file() and p.suffix.lower() in SUPPORTED
    }


if __name__ == "__main__":
    import sys

    target = Path(sys.argv[1] if len(sys.argv) > 1 else "../docs")
    for name, count in ingest_folder(target).items():
        print(f"{name}: {count} chunks")
