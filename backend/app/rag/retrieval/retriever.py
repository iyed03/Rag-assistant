"""Retrieve relevant document chunks for a user query."""
from typing import List, Optional

from langchain_core.documents import Document

from app.config import get_settings
from app.rag.vector_store.pinecone_store import similarity_search


def retrieve_context(
    query: str,
    top_k: Optional[int] = None,
    namespace: Optional[str] = None,
) -> List[Document]:
    """Fetch top-k most relevant chunks from Pinecone for the query."""
    s = get_settings()
    k = top_k or s.top_k_retrieve
    return similarity_search(query, k=k, namespace=namespace)
