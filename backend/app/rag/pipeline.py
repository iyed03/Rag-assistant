"""RAG Assistant pipeline: delegates to minimal_rag for full flow."""

from typing import Optional

from app.rag import minimal_rag


class RAGPipeline:
    """RAG Assistant pipeline: ask questions and ingest documents."""

    def __init__(self, namespace: Optional[str] = None):
        self.namespace = namespace

    def ask(self, question: str, top_k: Optional[int] = None) -> str:
        """Answer a question using RAG. Returns the answer text."""
        answer, _ = minimal_rag.query(question, namespace=self.namespace, top_k=top_k)
        return answer

    def ingest(self, content: bytes, filename: str) -> tuple[str, int]:
        """Ingest document: load → split → embed → store. Returns (document_id, chunks_count)."""
        return minimal_rag.ingest(content, filename, namespace=self.namespace)


def ask_question(question: str) -> str:
    """Answer a question using RAG (retrieve + generate). Returns the answer text."""
    answer, _ = minimal_rag.query(question)
    return answer
