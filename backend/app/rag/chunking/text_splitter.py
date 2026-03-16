"""Configurable text splitting for chunking documents."""
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config import get_settings


def get_text_splitter(
    chunk_size: int | None = None,
    chunk_overlap: int | None = None,
) -> RecursiveCharacterTextSplitter:
    """Return a RecursiveCharacterTextSplitter with app config defaults."""
    s = get_settings()
    return RecursiveCharacterTextSplitter(
        chunk_size=chunk_size or s.chunk_size,
        chunk_overlap=chunk_overlap or s.chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", " ", ""],
    )
