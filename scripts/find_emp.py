import sys
from pathlib import Path
root_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root_dir))

from app.ingestion.loader import load_pdf

pages = load_pdf("data/documents/enterprise_knowledge_base_10000.pdf")
emp_ids = ["EMP-05000", "EMP-09876"]

for emp in emp_ids:
    search_target = f"{emp} "
    found = False
    for p in pages:
        if search_target in p["text"]:
            print(f"=== Found {emp} Primary Record on Page {p['page_number']} ===")
            lines = p["text"].split("\n")
            for idx, line in enumerate(lines):
                if search_target in line:
                    start_idx = max(0, idx - 1)
                    end_idx = min(len(lines), idx + 8)
                    print("\n".join(lines[start_idx:end_idx]))
            print("-" * 50)
            found = True
            break
    if not found:
        print(f"=== {emp} NOT FOUND ===")
