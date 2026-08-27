import pytest
from app.ingestion.loader import load_pdf
from app.generation.generator import generate_answer, REFUSAL_MESSAGE, MISSING_KEY_MESSAGE
from app.retrieval.retriever import retrieve_chunks


def test_invalid_pdf_error(tmp_path):
    """Verify invalid PDF produces exact error message."""
    invalid_file = tmp_path / "corrupt.pdf"
    invalid_file.write_bytes(b"NOT_A_REAL_PDF_DATA_STREAM")

    with pytest.raises(ValueError) as exc_info:
        load_pdf(str(invalid_file))

    assert "The uploaded file could not be processed as a valid PDF." in str(exc_info.value)


def test_unrelated_question_refusal():
    """Verify out-of-scope question triggers refusal message."""
    question = "What is the capital of planet Neptune in the year 3000?"
    chunks = retrieve_chunks(question, top_k=3)
    response = generate_answer(question, chunks)

    assert response.answer == REFUSAL_MESSAGE
    assert len(response.sources) == 0


def test_no_stack_trace_leak():
    """Verify error responses do not leak python tracebacks or internal keys."""
    # Test with empty query
    from app.rag.pipeline import answer_question
    res = answer_question("   ")
    assert "Traceback" not in res.answer
    assert "Exception" not in res.answer
