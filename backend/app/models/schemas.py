"""API request and response schemas."""
from typing import Optional

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    """Single message in chat history."""

    role: str = Field(..., description="user or assistant")
    content: str = Field(..., description="Message content")


class ChatRequest(BaseModel):
    """Incoming chat request."""

    question: str = Field(..., min_length=1, description="User question")
    conversation_id: Optional[str] = Field(None, description="Optional session/conversation id")
    history: Optional[list[ChatMessage]] = Field(default_factory=list, description="Previous messages")


class ChatResponse(BaseModel):
    """Response from the RAG chat endpoint."""

    answer: str = Field(..., description="Generated answer")
    sources: list[str] = Field(default_factory=list, description="Retrieved document snippets or refs")
    conversation_id: Optional[str] = None


class DocumentUploadResponse(BaseModel):
    """Response after uploading and indexing a document."""

    document_id: str = Field(..., description="Unique document identifier")
    filename: str = Field(..., description="Original filename")
    chunks_indexed: int = Field(..., description="Number of chunks stored in vector DB")
    status: str = Field(default="indexed", description="Status of the operation")
