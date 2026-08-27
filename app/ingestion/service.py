import os
import time
import uuid
from typing import Dict, Any
import chromadb
from app.config import settings
from app.ingestion.loader import load_pdf
from app.ingestion.chunker import chunk_pages
from app.ingestion.embedder import embed_texts


def get_chroma_client() -> chromadb.PersistentClient:
    """Initialize and return persistent ChromaDB client."""
    os.makedirs(settings.chroma_persist_dir, exist_ok=True)
    return chromadb.PersistentClient(path=settings.chroma_persist_dir)


def get_documents_collection(reset: bool = False) -> chromadb.Collection:
    """Get or create the 'documents' collection with cosine similarity space."""
    client = get_chroma_client()
    if reset:
        try:
            client.delete_collection("documents")
        except Exception:
            pass
    return client.get_or_create_collection(
        name="documents",
        metadata={"hnsw:space": "cosine"}
    )


def ingest_document(file_path: str, batch_size: int = 50, reset_db: bool = True) -> Dict[str, Any]:
    """
    Complete document ingestion pipeline with incremental embedding & vector storage:
    PDF -> Load & Clean -> Chunk -> Embed -> ChromaDB Store

    Args:
        file_path: Path to the input PDF document
        batch_size: Number of chunks per progress batch
        reset_db: If True, resets the ChromaDB collection to ensure uniform vector dimensions

    Returns:
        Dict with complete execution timing and metrics.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File path does not exist: {file_path}")

    start_time = time.time()
    filename = os.path.basename(file_path)
    document_id = str(uuid.uuid4())

    # Step 1: Load and clean PDF
    print(f"[{filename}] Step 1/4: Extracting text from PDF pages...")
    pages_data = load_pdf(file_path)
    page_count = len(pages_data)

    # Step 2: Chunk pages into text units with metadata
    print(f"[{filename}] Step 2/4: Chunking {page_count} pages...")
    chunks = chunk_pages(pages_data)
    chunk_count = len(chunks)

    if not chunks:
        raise ValueError(f"No valid text chunks generated for '{filename}'.")

    # Step 3 & 4: Embedding & ChromaDB Storage
    print(f"[{filename}] Step 3/4 & 4/4: Embedding & storing {chunk_count} chunks in ChromaDB...")
    collection = get_documents_collection(reset=reset_db)

    total_embedded = 0
    total_stored = 0

    def on_progress(current: int, total: int):
        print(f"  Embedding progress: {current}/{total} chunks embedded...", end="\r")

    for i in range(0, chunk_count, batch_size):
        batch_chunks = chunks[i : i + batch_size]
        batch_ids = [c["chunk_id"] for c in batch_chunks]

        # Check existing vectors in ChromaDB to avoid redundant embedding API calls
        existing = collection.get(ids=batch_ids, include=["embeddings"])
        existing_id_set = set(existing.get("ids", [])) if existing else set()

        missing_chunks = [c for c in batch_chunks if c["chunk_id"] not in existing_id_set]

        if missing_chunks:
            missing_texts = [c["text"] for c in missing_chunks]
            missing_embeddings = embed_texts(missing_texts, progress_callback=on_progress)
            total_embedded += len(missing_embeddings)


            m_ids = [c["chunk_id"] for c in missing_chunks]
            m_docs = [c["text"] for c in missing_chunks]
            m_metadatas = [
                {
                    "filename": c["filename"],
                    "page_number": int(c["page_number"]),
                    "chunk_id": c["chunk_id"],
                    "document_id": document_id,
                }
                for c in missing_chunks
            ]

            collection.upsert(
                ids=m_ids,
                embeddings=missing_embeddings,
                documents=m_docs,
                metadatas=m_metadatas,
            )

        total_stored += len(batch_chunks)

    print()  # Newline after progress loop
    elapsed_time = round(time.time() - start_time, 2)

    return {
        "document_id": document_id,
        "filename": filename,
        "number_of_pages": page_count,
        "number_of_chunks": chunk_count,
        "embeddings_generated": total_embedded,
        "chroma_vectors_stored": total_stored,
        "ingestion_time_seconds": elapsed_time,
        "status": "indexed successfully"
    }
