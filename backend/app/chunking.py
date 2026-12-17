"""Split long text into overlapping chunks.

Overlap keeps a sentence that crosses a chunk boundary findable from both sides.
This module has no external dependencies, so it is easy to unit test.
"""


def chunk_text(text: str, chunk_size: int = 800, overlap: int = 150) -> list[str]:
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    if not 0 <= overlap < chunk_size:
        raise ValueError("overlap must be >= 0 and smaller than chunk_size")

    text = " ".join(text.split())  # normalize whitespace
    if not text:
        return []

    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        # Try not to cut a word in half: back up to the last space.
        if end < len(text):
            space = text.rfind(" ", start, end)
            if space > start:
                end = space
        chunks.append(text[start:end].strip())
        if end >= len(text):
            break
        # Step back by `overlap` characters, but always move forward.
        next_start = max(end - overlap, start + 1)
        # Start the next chunk at a word boundary.
        space = text.find(" ", next_start - 1, end)
        start = space + 1 if space != -1 and space + 1 < end else next_start
    return [c for c in chunks if c]
