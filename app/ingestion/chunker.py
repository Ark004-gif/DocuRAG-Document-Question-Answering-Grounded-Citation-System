import re
from typing import List, Dict, Any
from app.config import settings


def split_text_into_chunks(text: str, chunk_size: int = 800, chunk_overlap: int = 120) -> List[str]:
    """
    Splits text into overlapping chunks around word/paragraph boundaries.
    """
    if not text or not text.strip():
        return []

    if len(text) <= chunk_size:
        return [text.strip()]

    chunks = []
    start = 0
    text_length = len(text)

    while start < text_length:
        end = start + chunk_size

        if end >= text_length:
            chunk = text[start:].strip()
            if chunk:
                chunks.append(chunk)
            break

        # Try to find paragraph break or sentence break near boundary
        break_pos = -1
        # Look backwards from 'end' for double newline, single newline, period, or space
        for pattern in ["\n\n", "\n", ". ", " "]:
            pos = text.rfind(pattern, start + chunk_size // 2, end)
            if pos != -1:
                break_pos = pos + len(pattern)
                break

        if break_pos == -1 or break_pos <= start:
            break_pos = end

        chunk = text[start:break_pos].strip()
        if chunk:
            chunks.append(chunk)

        # Advance start position considering overlap
        start = max(start + 1, break_pos - chunk_overlap)

    return chunks


def chunk_pages(
    pages_data: List[Dict[str, Any]],
    chunk_size: int = None,
    chunk_overlap: int = None
) -> List[Dict[str, Any]]:
    """
    Process page data objects into individual chunks with metadata.

    Args:
        pages_data: List of dicts containing 'text', 'page_number', 'filename'
        chunk_size: Max characters per chunk (defaults to settings.chunk_size)
        chunk_overlap: Overlap characters between chunks (defaults to settings.chunk_overlap)

    Returns:
        List of dicts: [ {"chunk_id": str, "text": str, "filename": str, "page_number": int}, ... ]
    """
    size = chunk_size or settings.chunk_size
    overlap = chunk_overlap or settings.chunk_overlap

    all_chunks = []

    for page in pages_data:
        filename = page["filename"]
        page_number = page["page_number"]
        text = page["text"]

        # Clean filename prefix for ID generation
        clean_name = re.sub(r"[^a-zA-Z0-9_]", "_", filename).strip("_")

        text_chunks = split_text_into_chunks(text, chunk_size=size, chunk_overlap=overlap)

        for chunk_idx, chunk_text in enumerate(text_chunks, start=1):
            chunk_id = f"{clean_name}_p{page_number:03d}_c{chunk_idx:03d}"
            all_chunks.append({
                "chunk_id": chunk_id,
                "text": chunk_text,
                "filename": filename,
                "page_number": page_number,
            })

    return all_chunks
