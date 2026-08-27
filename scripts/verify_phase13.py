import sys
import time
from pathlib import Path

root_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root_dir))

from fastapi.testclient import TestClient
from app.main import app


def run_phase13_verification():
    print("==================================================")
    print("PHASE 13 — LOCAL PRODUCTION-LIKE RUN VERIFICATION GATE")
    print("==================================================")

    test_cases = [
        {
            "id": 1,
            "title": "Test 1 — Direct Question",
            "question": "What department does EMP-00037 belong to?",
            "expected_keyword": "Customer Success",
            "expected_page": 5,
        },
        {
            "id": 2,
            "title": "Test 2 — Specific Question",
            "question": "Where is EMP-00152 located?",
            "expected_keyword": "Delhi",
            "expected_page": 20,
        },
        {
            "id": 3,
            "title": "Test 3 — Out-of-Scope Question",
            "question": "Who will win the next FIFA World Cup?",
            "expected_keyword": "I couldn't find enough information",
            "expected_page": None,
        },
        {
            "id": 4,
            "title": "Test 4 — Paraphrased Question",
            "question": "Which department handles EMP-00037?",
            "expected_keyword": "Customer Success",
            "expected_page": 5,
        },
        {
            "id": 5,
            "title": "Test 5 — Multi-Source Question",
            "question": "What are the locations for EMP-00152 and EMP-02481?",
            "expected_keyword": "Delhi",
            "expected_page": 20,
        },
    ]

    client = TestClient(app)
    all_passed = True

    for test in test_cases:
        print(f"\n--- {test['title']} ---")
        print(f"Question: '{test['question']}'")

        # Retry loop for API rate limit resilience
        max_retries = 4
        data = None

        for attempt in range(max_retries):
            res = client.post("/query", json={"question": test["question"]})
            assert res.status_code == 200
            data = res.json()

            if "An error occurred while communicating" in data["answer"]:
                print(f"  [Attempt {attempt + 1}] Rate limit hit, backing off for 12s...")
                time.sleep(12)
            else:
                break

        print("\n[Generated Answer]:")
        print(data["answer"])

        print("\n[Cited Sources]:")
        if data["sources"]:
            for s in data["sources"]:
                print(f"  - File: {s['filename']} | Page: {s['page_number']} | Chunk ID: {s['chunk_id']}")
        else:
            print("  - 0 sources (Refusal / No context)")

        passed = test["expected_keyword"].lower() in data["answer"].lower()
        print(f"\nResult: {'PASSED' if passed else 'FAILED'}")

        if not passed:
            all_passed = False

        time.sleep(2.0)  # Pace queries to respect API RPM limit

    print("\n==================================================")
    print("PHASE 13 VERIFICATION GATE SUMMARY")
    print("==================================================")
    print(f"Server Host: http://127.0.0.1:8000")
    print(f"Web UI:      http://127.0.0.1:8000/ui")
    print(f"Swagger API: http://127.0.0.1:8000/docs")
    print(f"Overall Phase 13 Status: {'PASSED (All 5 production manual test cases verified)' if all_passed else 'FAILED'}")
    print("==================================================")


if __name__ == "__main__":
    run_phase13_verification()
