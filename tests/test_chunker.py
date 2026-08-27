import pytest
from app.ingestion.chunker import split_text_into_chunks, chunk_pages


def test_empty_text():
    """Empty text returns an empty list of chunks."""
    assert split_text_into_chunks("", chunk_size=500, chunk_overlap=100) == []
    assert split_text_into_chunks("   ", chunk_size=500, chunk_overlap=100) == []


def test_small_text():
    """Text smaller than chunk_size produces exactly 1 chunk."""
    small_text = "This is a brief sentence under chunk size limit."
    chunks = split_text_into_chunks(small_text, chunk_size=200, chunk_overlap=50)
    assert len(chunks) == 1
    assert chunks[0] == small_text


def test_large_text_chunking():
    """Large text exceeding chunk_size produces multiple chunks."""
    words = ["word" + str(i) for i in range(300)]
    large_text = " ".join(words)
    chunks = split_text_into_chunks(large_text, chunk_size=200, chunk_overlap=50)
    assert len(chunks) > 1
    assert all(len(c) > 0 for c in chunks)


test_overlap_text = "WordA " * 30 + "WordB " * 30 + "WordC " * 30

def test_chunk_overlap():
    """Verify consecutive chunks share overlapping tokens/content."""
    chunks = split_text_into_chunks(test_overlap_text, chunk_size=100, chunk_overlap=30)
    assert len(chunks) >= 2
    # Check that adjacent chunks share overlapping text
    overlap_found = any(
        w in chunks[1] for w in chunks[0].split() if len(w) > 3
    )
    assert overlap_found


def test_no_empty_chunks():
    """Ensure no empty strings or whitespace-only chunks are generated."""
    text_with_spaces = "Hello world.\n\n\n\n   \n\nSecond paragraph content."
    chunks = split_text_into_chunks(text_with_spaces, chunk_size=100, chunk_overlap=20)
    assert all(c.strip() != "" for c in chunks)


def test_chunk_pages_structure():
    """Verify chunk_pages preserves page numbers and chunk_id structure."""
    pages = [
        {"text": "Page one text content.", "page_number": 1, "filename": "doc.pdf"},
        {"text": "Page two text content.", "page_number": 2, "filename": "doc.pdf"},
    ]
    chunks = chunk_pages(pages, chunk_size=200, chunk_overlap=50)
    assert len(chunks) == 2
    assert chunks[0]["page_number"] == 1
    assert chunks[1]["page_number"] == 2
    assert "chunk_id" in chunks[0]
