import os
import re
from typing import List, Dict, Any
import pymupdf as fitz


def clean_text(text: str) -> str:
    """
    Clean extracted raw text:
    - Replace Windows carriage returns
    - Collapse 3+ newlines to 2 newlines
    - Normalize non-newline whitespace
    - Strip leading/trailing whitespace
    """
    if not text:
        return ""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def load_pdf(file_path: str) -> List[Dict[str, Any]]:
    """
    Load a PDF document using PyMuPDF (fitz), extract clean text per page,
    and preserve 1-based page numbers and metadata.

    Returns:
        List of dicts: [ {"text": str, "page_number": int, "filename": str}, ... ]
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    filename = os.path.basename(file_path)

    try:
        doc = fitz.open(file_path)
    except Exception:
        raise ValueError("The uploaded file could not be processed as a valid PDF.")

    pages_data = []

    try:
        for page_idx in range(len(doc)):
            page_num = page_idx + 1
            page = doc[page_idx]
            raw_text = page.get_text("text") or ""
            cleaned = clean_text(raw_text)

            if cleaned:
                pages_data.append({
                    "text": cleaned,
                    "page_number": page_num,
                    "filename": filename,
                })
    finally:
        doc.close()

    if not pages_data:
        raise ValueError("No readable text was found in this document.")

    return pages_data
