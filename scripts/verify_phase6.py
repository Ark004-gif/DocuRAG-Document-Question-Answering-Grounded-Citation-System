import sys
from pathlib import Path

root_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root_dir))

from app.rag.pipeline import answer_question


def run_phase6_verification():
    print("==================================================")
    print("PHASE 6 — EMPLOYEE DATASET RAG PIPELINE VERIFICATION")
    print("==================================================")

    test_cases = [
        {
            "id": 1,
            "question": "What department does EMP-00037 belong to?",
            "expected_answer": "Customer Success (Role: Data Analyst, Location: Gurugram)",
            "expected_page": 5,
        },
        {
            "id": 2,
            "question": "Where is EMP-00152 located?",
            "expected_answer": "Delhi (Department: Legal, Role: Operations Manager)",
            "expected_page": 20,
        },
        {
            "id": 3,
            "question": "What is the role of EMP-02481?",
            "expected_answer": "Security Analyst (Department: Sales, Location: Mumbai)",
            "expected_page": 312,
        },
        {
            "id": 4,
            "question": "How many years of experience does EMP-05000 have?",
            "expected_answer": "1 year (Department: Legal, Location: Delhi)",
            "expected_page": 626,
        },
        {
            "id": 5,
            "question": "How many annual leave days does EMP-09876 receive?",
            "expected_answer": "24 annual leave days (Department: Engineering, Location: Pune)",
            "expected_page": 1236,
        },
        {
            "id": 6,
            "question": "Who won the Nobel Prize in Physics in 2023?",
            "expected_answer": "Refusal: I couldn't find enough information in the provided documents to answer this question reliably.",
            "expected_page": None,
        },
    ]

    all_passed = True

    for test in test_cases:
        qid = test["id"]
        q = test["question"]
        expected = test["expected_answer"]

        print(f"\n--------------------------------------------------")
        print(f"TEST {qid}: {q}")
        print(f"Expected Answer Concept: {expected}")

        result = answer_question(q)

        sources_str = []
        if result.sources:
            for s in result.sources:
                sources_str.append(f"File: {s.filename} | Page: {s.page_number} | Chunk ID: {s.chunk_id} | Similarity: {s.similarity_score:.4f}")
        else:
            sources_str.append("0 sources (Refusal / No context)")

        print("\n[Retrieved Sources]:")
        for src in sources_str:
            print(f"  - {src}")

        print("\n[Generated Answer]:")
        print(result.answer)

        # Verification check logic
        if qid == 6:
            match = "I couldn't find enough information" in result.answer
        else:
            # Check if answer contains expected key info
            if qid == 1:
                match = "Customer Success" in result.answer
            elif qid == 2:
                match = "Delhi" in result.answer
            elif qid == 3:
                match = "Security Analyst" in result.answer
            elif qid == 4:
                match = "1" in result.answer
            elif qid == 5:
                match = "24" in result.answer

        print(f"\nAnswer Matches Source: {'YES' if match else 'NO'}")
        print(f"Retrieval Status: {'SUCCESS' if result.retrieved_chunks else 'REFUSAL / NO CHUNKS'}")

        if not match:
            all_passed = False

    print("\n==================================================")
    print("PHASE 6 VERIFICATION SUMMARY")
    print("==================================================")
    print(f"Overall Phase 6 Status: {'PASSED (All 6 test cases verified)' if all_passed else 'FAILED'}")
    print("==================================================")


if __name__ == "__main__":
    run_phase6_verification()
