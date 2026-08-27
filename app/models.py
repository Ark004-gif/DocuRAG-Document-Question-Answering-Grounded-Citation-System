from typing import List, Optional
from pydantic import BaseModel, Field


class DocumentMetadata(BaseModel):
    filename: str = Field(..., description="Name of the source document file")
    document_id: str = Field(..., description="Unique identifier for the document")
    page_number: int = Field(..., description="1-based page number where the chunk originates")
    chunk_id: str = Field(..., description="Unique identifier for the chunk")


class QueryRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        max_length=1000,
        description="User question to answer against knowledge base (max 1000 chars)"
    )
    top_k: Optional[int] = Field(
        default=None,
        ge=1,
        le=20,
        description="Optional override for number of chunks to retrieve (1-20)"
    )


class SourceReference(BaseModel):
    filename: str = Field(..., description="Name of the source file")
    page_number: int = Field(..., description="Page number of the source chunk")
    chunk_id: str = Field(..., description="Unique identifier of the chunk")
    similarity_score: float = Field(..., description="Similarity or relevance score")


class RetrievedChunk(BaseModel):
    chunk_id: str = Field(..., description="Unique chunk identifier")
    text: str = Field(..., description="Extracted chunk text content")
    filename: str = Field(..., description="Source document filename")
    page_number: int = Field(..., description="1-based page number")
    similarity_score: float = Field(..., description="Relevance / similarity score")


class QueryResponse(BaseModel):
    answer: str = Field(..., description="Generated grounded answer or refusal response")
    sources: List[SourceReference] = Field(default_factory=list, description="Source references cited")
    retrieved_chunks: List[RetrievedChunk] = Field(default_factory=list, description="Retrieved chunks used for context")
