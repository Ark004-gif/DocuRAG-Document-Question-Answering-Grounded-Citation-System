from typing import Optional
from app.models import QueryResponse
from app.retrieval.retriever import retrieve_chunks
from app.generation.generator import generate_answer


def answer_question(question: str, top_k: Optional[int] = None) -> QueryResponse:
    """
    Complete end-to-end Basic RAG Pipeline:
    Question -> Retrieve Top-K Chunks -> Context Builder -> Gemini LLM -> Answer & Sources

    Args:
        question: User query string
        top_k: Optional override for number of relevant chunks to retrieve

    Returns:
        QueryResponse containing answer, sources list, and retrieved_chunks list.
    """
    if not question or not question.strip():
        return QueryResponse(
            answer="Question cannot be empty. Please ask a valid question.",
            sources=[],
            retrieved_chunks=[]
        )

    # Step 1: Retrieve relevant document chunks from vector database
    retrieved_chunks = retrieve_chunks(question.strip(), top_k=top_k)

    # Step 2: Build context & generate grounded answer using Gemini LLM
    response = generate_answer(question.strip(), retrieved_chunks)

    return response
