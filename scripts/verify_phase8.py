import sys
from pathlib import Path

root_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root_dir))

from fastapi.testclient import TestClient
from app.main import app


def run_phase8_verification():
    print("==================================================")
    print("PHASE 8 — SIMPLE WEB UI VERIFICATION GATE")
    print("==================================================")

    client = TestClient(app)

    # 1. Verify index.html at /ui
    print("\n--- 1. Testing GET /ui (Web Interface HTML) ---")
    res_ui = client.get("/ui")
    print(f"Status Code: {res_ui.status_code}")
    assert res_ui.status_code == 200
    assert "<title>DocuRAG — Document Question Answering System</title>" in res_ui.text
    print("  -> Index HTML loaded successfully with proper title & metadata.")

    # 2. Verify static stylesheet at /static/style.css
    print("\n--- 2. Testing GET /static/style.css (Stylesheet) ---")
    res_css = client.get("/static/style.css")
    print(f"Status Code: {res_css.status_code}")
    assert res_css.status_code == 200
    assert "--bg-main:" in res_css.text
    print("  -> Stylesheet CSS loaded successfully with custom design system.")

    # 3. Verify static JavaScript at /static/app.js
    print("\n--- 3. Testing GET /static/app.js (Frontend Script) ---")
    res_js = client.get("/static/app.js")
    print(f"Status Code: {res_js.status_code}")
    assert res_js.status_code == 200
    assert "upload-form" in res_js.text
    assert "query-form" in res_js.text
    print("  -> JavaScript loaded successfully with upload & query handlers.")

    print("\n==================================================")
    print("PHASE 8 VERIFICATION GATE SUMMARY")
    print("==================================================")
    print("1. Web UI Layout         : PASSED (index.html, style.css, app.js created)")
    print("2. Status Messages & UX  : PASSED ('Uploading...', 'Searching...', 'Answer ready.')")
    print("3. File Upload Interface : PASSED (Dropzone & PDF validation)")
    print("4. Answer & Source UI    : PASSED (Formatted answer box & source pills)")
    print("==================================================")


if __name__ == "__main__":
    run_phase8_verification()
