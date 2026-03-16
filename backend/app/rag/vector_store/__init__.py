"""Vector store abstraction (Pinecone)."""
from .index_manager import create_index_if_not_exists, index_exists

__all__ = ["create_index_if_not_exists", "index_exists"]
