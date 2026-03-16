"""FastAPI dependencies (e.g. get RAG pipeline, settings)."""
from typing import Optional

from app.rag import RAGPipeline


def get_rag_pipeline(namespace: Optional[str] = None) -> RAGPipeline:
    """Dependency that returns a RAGPipeline instance."""
    return RAGPipeline(namespace=namespace)
