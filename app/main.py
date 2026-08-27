import os
import shutil
import logging
from pathlib import Path
from fastapi import FastAPI, File, UploadFile, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.models import QueryRequest, QueryResponse
from app.ingestion.service import ingest_document
from app.rag.pipeline import answer_question

logger = logging.getLogger("docu_rag.api")

app = FastAPI(
    title="DocuRAG",
    description="Document Question Answering System powered by Basic RAG",
    version="0.1.0"
)

# CORS configuration for local development
allowed_origins = [
    "http://localhost:8000",
    "http://127.0.0.1:8000",
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

# Mount static files directory for frontend assets
static_dir = Path(__file__).resolve().parent / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

MAX_FILE_SIZE_BYTES = 50 * 1024 * 1024  # 50 MB upload limit


@app.get("/")
def root():
    """Root endpoint returning service identity."""
    return {"status": "ok", "service": "DocuRAG"}


@app.get("/ui")
def serve_ui():
    """Serves the DocuRAG Web User Interface."""
    index_path = static_dir / "index.html"
    if index_path.exists():
        from fastapi.responses import FileResponse
        return FileResponse(index_path)
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Web UI index.html file not found.")


@app.get("/health")
def health_check():
    """Health check endpoint for service monitoring."""
    return {"status": "healthy"}


@app.post("/query", response_model=QueryResponse)
def query_rag(request: QueryRequest):
    """
    RAG Query Endpoint.
    Accepts natural language questions, validates input, retrieves relevant chunks,
    and returns grounded answer with source citations.
    """
    cleaned_question = request.question.strip()
    if not cleaned_question:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Question field cannot be empty or whitespace only."
        )

    if len(cleaned_question) > 1000:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Question exceeds maximum allowed length of 1000 characters."
        )

    logger.info(f"Query received: '{cleaned_question[:80]}...'")

    try:
        response = answer_question(cleaned_question, top_k=request.top_k)
        logger.info(f"Query generation completed: {len(response.sources)} sources cited.")
        return response
    except Exception as e:
        logger.error(f"Error occurred while processing query: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred while processing your question."
        )


@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """
    PDF Document Upload Endpoint with Security & File Validation.
    Validates file extension, size limit, sanitizes filename, and ingests document.
    """
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No filename provided in upload request."
        )

    # 1. Path Traversal Protection & Extension Check
    safe_filename = os.path.basename(file.filename)
    if not safe_filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The uploaded file must be a valid PDF with a '.pdf' extension."
        )

    # 2. File Size Validation
    file_bytes = await file.read()
    if len(file_bytes) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Uploaded file size exceeds the 50 MB limit."
        )

    # Reset buffer position for saving
    await file.seek(0)

    # 3. Safe Temporary Filesystem Storage
    upload_dir = Path("data/documents")
    upload_dir.mkdir(parents=True, exist_ok=True)
    temp_path = upload_dir / safe_filename

    try:
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        logger.error(f"Failed to save uploaded file '{safe_filename}': {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save uploaded file to local server storage."
        )

    logger.info(f"Document uploaded successfully: '{safe_filename}' ({len(file_bytes)} bytes)")

    # 4. Document Ingestion
    try:
        result = ingest_document(str(temp_path))
        logger.info(f"Document indexed: '{result['filename']}' ({result['number_of_pages']} pages, {result['number_of_chunks']} chunks)")
        return {
            "filename": result["filename"],
            "pages": result["number_of_pages"],
            "chunks": result["number_of_chunks"],
            "status": "indexed"
        }
    except ValueError as ve:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(ve)
        )
    except Exception as e:
        logger.error(f"Ingestion failed for file '{safe_filename}': {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process and index the uploaded document."
        )
