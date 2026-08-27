from unittest.mock import patch
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.models import QueryResponse, SourceReference, RetrievedChunk

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "DocuRAG"}


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


@patch("app.main.answer_question")
def test_query_endpoint_mocked(mock_answer_question):
    """Test POST /query with mocked LLM pipeline to avoid external API calls."""
    mock_answer_question.return_value = QueryResponse(
        answer="EMP-00037 belongs to Customer Success.",
        sources=[
            SourceReference(
                filename="enterprise_knowledge_base_10000.pdf",
                page_number=5,
                chunk_id="enterprise_p005_c002",
                similarity_score=0.85
            )
        ],
        retrieved_chunks=[
            RetrievedChunk(
                chunk_id="enterprise_p005_c002",
                text="EMP-00037 Department: Customer Success",
                filename="enterprise_knowledge_base_10000.pdf",
                page_number=5,
                similarity_score=0.85
            )
        ]
    )

    response = client.post("/query", json={"question": "What department does EMP-00037 belong to?"})
    assert response.status_code == 200
    data = response.json()
    assert data["answer"] == "EMP-00037 belongs to Customer Success."
    assert len(data["sources"]) == 1
    assert data["sources"][0]["page_number"] == 5


def test_query_endpoint_empty_question():
    response = client.post("/query", json={"question": "   "})
    assert response.status_code in [400, 422]


def test_upload_endpoint_invalid_extension():
    response = client.post(
        "/upload",
        files={"file": ("invalid_file.txt", b"Hello world text file", "text/plain")}
    )
    assert response.status_code == 400
    assert "must be a valid PDF" in response.json()["detail"]
