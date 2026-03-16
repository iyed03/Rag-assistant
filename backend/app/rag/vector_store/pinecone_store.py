"""Pinecone vector store: similarity search and document storage for RAG Assistant."""
import os
from typing import List, Optional

from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_pinecone import PineconeVectorStore

from app.config import get_settings


def _env_pinecone() -> None:
    """Configure Pinecone environment variables from settings."""
    s = get_settings()
    if s.pinecone_api_key:
        os.environ["PINECONE_API_KEY"] = s.pinecone_api_key
    if s.pinecone_environment:
        os.environ["PINECONE_ENV"] = s.pinecone_environment


def _get_vector_store(namespace: Optional[str] = None) -> PineconeVectorStore:
    """Create configured PineconeVectorStore instance."""
    _env_pinecone()
    s = get_settings()
    embeddings = OpenAIEmbeddings(
        model=s.openai_embedding_model,
        openai_api_key=s.openai_api_key,
    )
    return PineconeVectorStore(
        index_name=s.pinecone_index_name,
        embedding=embeddings,
        namespace=namespace,
    )


def similarity_search(
    query: str,
    k: Optional[int] = None,
    namespace: Optional[str] = None,
) -> List[Document]:
    """Retrieve top-k most relevant chunks from Pinecone for the query."""
    s = get_settings()
    vs = _get_vector_store(namespace=namespace)
    return vs.similarity_search(query, k=k or s.top_k_retrieve)


def add_documents(
    chunks: List[Document],
    namespace: Optional[str] = None,
    ids: Optional[List[str]] = None,
) -> None:
    """Add document chunks to Pinecone with embeddings."""
    vs = _get_vector_store(namespace=namespace)
    vs.add_documents(chunks, ids=ids)
