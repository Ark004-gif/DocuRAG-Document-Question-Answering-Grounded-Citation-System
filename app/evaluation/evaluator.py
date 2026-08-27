import time
import logging
from typing import List, Dict, Any
from app.rag.pipeline import answer_question

# Structured logger for RAG application metrics
logger = logging.getLogger("docu_rag.evaluation")


def log_query_execution(
    question: str,
    top_score: float,
    num_chunks: int,
    llm_time: float,
    total_time: float,
    retrieved_chunk_ids: List[str]
) -> None:
    """
    Log structured query execution metrics for observability.
    """
    log_msg = (
        "\n[QUERY EXECUTED]\n"
        f"Time:               {time.strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"Question:           '{question}'\n"
        f"Top Score:          {top_score:.4f}\n"
        f"Chunks Retrieved:   {num_chunks}\n"
        f"Retrieved Chunk IDs:{retrieved_chunk_ids}\n"
        f"LLM Time:           {llm_time:.3f}s\n"
        f"Total Time:         {total_time:.3f}s\n"
    )
    logger.info(log_msg)


def evaluate_rag_pipeline(test_cases: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Run evaluation benchmark over sample questions to compute:
    - Retrieval Hit Rate
    - Answer Groundedness / Success Rate
    - Average Pipeline Latency
    """
    total_questions = len(test_cases)
    hits = 0
    successes = 0
    total_latency = 0.0

    eval_results = []

    for test in test_cases:
        question = test["question"]
        expected_page = test.get("expected_page")
        expected_keyword = test.get("expected_keyword")

        start_time = time.perf_counter()
        response = answer_question(question)
        elapsed = time.perf_counter() - start_time
        total_latency += elapsed

        # Check retrieval hit rate (did expected page get retrieved?)
        retrieved_pages = [c.page_number for c in response.retrieved_chunks]
        hit = (expected_page in retrieved_pages) if expected_page else len(response.retrieved_chunks) > 0
        if hit:
            hits += 1

        # Check answer success rate (is key information present in generated answer?)
        if expected_keyword:
            success = expected_keyword.lower() in response.answer.lower()
        else:
            success = len(response.answer) > 0 and "I couldn't find enough information" not in response.answer

        if success:
            successes += 1

        eval_results.append({
            "question": question,
            "latency": round(elapsed, 3),
            "hit": hit,
            "success": success,
            "sources_count": len(response.sources),
        })

    retrieval_hit_rate = (hits / total_questions) * 100.0 if total_questions > 0 else 0.0
    answer_success_rate = (successes / total_questions) * 100.0 if total_questions > 0 else 0.0
    avg_latency = total_latency / total_questions if total_questions > 0 else 0.0

    return {
        "questions_tested": total_questions,
        "retrieval_hit_rate": round(retrieval_hit_rate, 2),
        "answer_success_rate": round(answer_success_rate, 2),
        "avg_pipeline_latency_seconds": round(avg_latency, 3),
        "detailed_results": eval_results,
    }
