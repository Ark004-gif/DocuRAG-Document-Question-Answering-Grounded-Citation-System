import pytest
from app.retrieval.retriever import retrieve_chunks


def test_retriever_query_a_direct_question():
    """Query A: Direct question answered by the document."""
    question = "What is the leave and vacation policy?"
    results = retrieve_chunks(question, top_k=3)

    assert len(results) > 0
    assert all(hasattr(r, "similarity_score") for r in results)
    assert all(hasattr(r, "page_number") for r in results)
    assert all(hasattr(r, "filename") for r in results)
    # Highest similarity chunk should have a strong score
    assert results[0].similarity_score > 0.2


def test_retriever_query_b_unrelated_question():
    """Query B: Unrelated question outside document context."""
    question = "What is the capital of Mars and who won the 1998 FIFA World Cup final?"
    results = retrieve_chunks(question, top_k=5)

    # Chunks returned for unrelated query should have low similarity score
    if results:
        top_score = results[0].similarity_score
        assert top_score < 0.45, f"Expected low similarity score for unrelated question, got {top_score}"


def test_retriever_query_c_multi_section():
    """Query C: Question covering multiple topics."""
    question = "What are the rules regarding employee travel expenses and remote working?"
    results = retrieve_chunks(question, top_k=5)

    assert len(results) >= 2
    # Verify multiple distinct chunks are returned
    chunk_ids = {r.chunk_id for r in results}
    assert len(chunk_ids) >= 2
