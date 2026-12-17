import pytest

from app.chunking import chunk_text


def test_empty_text_returns_no_chunks():
    assert chunk_text("   ") == []


def test_short_text_is_one_chunk():
    assert chunk_text("hello world", chunk_size=100, overlap=10) == ["hello world"]


def test_chunks_respect_max_size():
    text = "word " * 1000
    for chunk in chunk_text(text, chunk_size=200, overlap=50):
        assert len(chunk) <= 200


def test_chunks_overlap():
    text = " ".join(f"w{i}" for i in range(300))
    chunks = chunk_text(text, chunk_size=100, overlap=30)
    assert len(chunks) > 1
    # The end of one chunk should appear at the start of the next one.
    last_word = chunks[0].split()[-1]
    assert last_word in chunks[1]


def test_all_words_are_kept():
    words = [f"w{i}" for i in range(500)]
    chunks = chunk_text(" ".join(words), chunk_size=120, overlap=20)
    joined = " ".join(chunks)
    assert all(w in joined.split() for w in words)


def test_bad_overlap_raises():
    with pytest.raises(ValueError):
        chunk_text("abc", chunk_size=10, overlap=10)
