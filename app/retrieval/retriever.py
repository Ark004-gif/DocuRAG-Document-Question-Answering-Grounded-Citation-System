import re
import logging
from typing import List, Optional
import chromadb
from app.config import settings
from app.models import RetrievedChunk
from app.ingestion.embedder import embed_query
from app.ingestion.service import get_documents_collection

logger = logging.getLogger("docu_rag.retriever")


def retrieve_chunks(
    question: str,
    top_k: Optional[int] = None,
    min_score: Optional[float] = None
) -> List[RetrievedChunk]:
    """
    Retrieve the most relevant document chunks for a user question from ChromaDB.
    Supports hybrid entity-aware filtering and handles database errors gracefully.
    """
    if not question or not question.strip():
        return []

    k = top_k or settings.top_k
    query_text = question.strip()

    try:
        query_vector = embed_query(query_text)
        collection = get_documents_collection()
        total_docs = collection.count()

        if total_docs == 0:
            return []

        effective_k = min(k, total_docs)

        # Detect entity ID patterns (e.g. EMP-00037) for targeted substring filtering
        emp_matches = re.findall(r"\bEMP-\d{5}\b", query_text, re.IGNORECASE)
        where_doc = None
        if emp_matches:
            target_emp = emp_matches[0].upper()
            where_doc = {"$contains": target_emp}

        results = None
        if where_doc:
            try:
                results = collection.query(
                    query_embeddings=[query_vector],
                    n_results=effective_k,
                    where_document=where_doc,
                    include=["documents", "metadatas", "distances"]
                )
            except Exception as filter_err:
                logger.warning(f"Filtered query failed, falling back to standard query: {filter_err}")
                results = None

        if not results or not results.get("documents") or not results["documents"][0]:
            results = collection.query(
                query_embeddings=[query_vector],
                n_results=effective_k,
                include=["documents", "metadatas", "distances"]
            )

        if not results or not results.get("documents") or not results["documents"][0]:
            return []

        docs = results["documents"][0]
        metadatas = results["metadatas"][0]
        distances = results["distances"][0]

        retrieved_chunks: List[RetrievedChunk] = []

        for text, meta, dist in zip(docs, metadatas, distances):
            similarity_score = round(max(0.0, min(1.0, 1.0 - float(dist))), 4)

            if min_score is not None and similarity_score < min_score:
                continue

            chunk = RetrievedChunk(
                chunk_id=meta.get("chunk_id", "unknown"),
                text=text,
                filename=meta.get("filename", "unknown"),
                page_number=int(meta.get("page_number", 1)),
                similarity_score=similarity_score
            )
            retrieved_chunks.append(chunk)

        retrieved_chunks.sort(key=lambda c: c.similarity_score, reverse=True)
        return retrieved_chunks

    except Exception as db_err:
        logger.error(f"Vector database retrieval error: {str(db_err)}", exc_info=True)
        return []
