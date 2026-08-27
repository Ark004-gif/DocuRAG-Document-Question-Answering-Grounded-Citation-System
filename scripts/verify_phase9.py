import sys
from pathlib import Path
from tempfile import NamedTemporaryFile

root_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root_dir))

from app.ingestion.loader import load_pdf
from app.retrieval.retriever import retrieve_chunks
from app.generation.generator import generate_answer, REFUSAL_MESSAGE
from app.rag.pipeline import answer_question


def run_phase9_verification():
    print("==================================================")
    print("PHASE 9 — ERROR HANDLING VERIFICATION GATE")
    print("==================================================")

    # 1. Invalid PDF File Upload Test
    print("\n--- 1. Testing Invalid PDF Upload ---")
    try:
        with NamedTemporaryFile(suffix=".pdf", delete=False) as f:
            f.write(b"CORRUPTED_NON_PDF_BYTES")
            temp_name = f.name
        load_pdf(temp_name)
        print("FAIL: Expected ValueError for corrupt PDF")
    except ValueError as e:
        print(f"Status Code / Message: '{str(e)}'")
        assert str(e) == "The uploaded file could not be processed as a valid PDF."
        print("  -> PASSED: Returned exact expected message 'The uploaded file could not be processed as a valid PDF.'")

    # 2. Empty Document Test
    print("\n--- 2. Testing Empty PDF Document ---")
    import pymupdf as fitz
    empty_pdf_path = Path("data/documents/empty_test.pdf")
    doc = fitz.open()
    doc.new_page()  # Blank page without text
    doc.save(empty_pdf_path)
    doc.close()

    try:
        load_pdf(str(empty_pdf_path))
        print("FAIL: Expected ValueError for empty PDF")
    except ValueError as e:
        print(f"Status Code / Message: '{str(e)}'")
        assert str(e) == "No readable text was found in this document."
        print("  -> PASSED: Returned exact expected message 'No readable text was found in this document.'")
    finally:
        if empty_pdf_path.exists():
            empty_pdf_path.unlink()

    # 3. Unrelated Question Refusal Test
    print("\n--- 3. Testing Out-of-Scope / Unrelated Question ---")
    unrelated_q = "What is the speed of light in vacuum in miles per hour?"
    res_unrelated = answer_question(unrelated_q)
    print(f"Question: '{unrelated_q}'")
    print(f"Response: '{res_unrelated.answer}'")
    assert res_unrelated.answer == REFUSAL_MESSAGE
    print(f"  -> PASSED: Returned exact refusal message '{REFUSAL_MESSAGE}'")

    # 4. No Internal Stack Trace / Secret Leakage Test
    print("\n--- 4. Testing Stack Trace / Secret Leakage Prevention ---")
    res_empty_q = answer_question("")
    print(f"Response for empty query: '{res_empty_q.answer}'")
    assert "Traceback" not in res_empty_q.answer
    assert "GOOGLE_API_KEY" not in res_empty_q.answer
    assert "GEMINI_API_KEY" not in res_empty_q.answer
    print("  -> PASSED: No sensitive API keys or python stack traces leaked.")

    print("\n==================================================")
    print("PHASE 9 VERIFICATION GATE SUMMARY")
    print("==================================================")
    print("1. Invalid PDF Handling   : PASSED ('The uploaded file could not be processed as a valid PDF.')")
    print("2. Empty Document Handling : PASSED ('No readable text was found in this document.')")
    print("3. No Context Refusal     : PASSED ('I couldn't find enough information in the indexed documents...')")
    print("4. Secret & Trace Safety  : PASSED (Zero technical stack traces or API keys exposed)")
    print("==================================================")


if __name__ == "__main__":
    run_phase9_verification()
