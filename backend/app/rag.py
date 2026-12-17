"""Retrieve relevant chunks and ask the LLM to answer with citations."""
from anthropic import Anthropic

from . import config
from .ingest import get_collection

SYSTEM_PROMPT = """You answer questions using ONLY the numbered sources provided.
Cite sources inline like [1] or [2]. If the sources do not contain the answer,
say "I don't know based on the provided documents." Never invent facts."""


def retrieve(question: str, k: int = config.TOP_K) -> list[dict]:
    result = get_collection().query(query_texts=[question], n_results=k)
    return [
        {"text": doc, "source": meta["source"], "chunk": meta["chunk"], "distance": dist}
        for doc, meta, dist in zip(
            result["documents"][0], result["metadatas"][0], result["distances"][0]
        )
    ]


def build_context(chunks: list[dict]) -> str:
    return "\n\n".join(
        f"[{i}] (from {c['source']}, chunk {c['chunk']})\n{c['text']}"
        for i, c in enumerate(chunks, start=1)
    )


def answer(question: str) -> dict:
    chunks = retrieve(question)
    if not chunks:
        return {"answer": "No documents have been ingested yet.", "sources": []}

    client = Anthropic(api_key=config.ANTHROPIC_API_KEY)
    response = client.messages.create(
        model=config.LLM_MODEL,
        max_tokens=800,
        system=SYSTEM_PROMPT,
        messages=[{
            "role": "user",
            "content": f"Sources:\n{build_context(chunks)}\n\nQuestion: {question}",
        }],
    )
    return {
        "answer": response.content[0].text,
        # Each source includes its text, so the UI can show exactly what the answer used.
        "sources": [{"id": i, "source": c["source"], "chunk": c["chunk"], "text": c["text"]}
                    for i, c in enumerate(chunks, start=1)],
        "usage": {"input_tokens": response.usage.input_tokens,
                  "output_tokens": response.usage.output_tokens},
    }
