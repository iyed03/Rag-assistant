"""Load documents from PDF and text files using LangChain document loaders."""
import tempfile
from pathlib import Path
from typing import List

from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader, TextLoader


class DocumentLoader:
    """Load and parse PDF or text files into LangChain Document objects."""

    SUPPORTED_EXTENSIONS = (".pdf", ".txt")

    def load_file(self, file_path: str | Path) -> List[Document]:
        """Load a single file and return list of Document (one per page or full text)."""
        path = Path(file_path)
        if path.suffix.lower() not in self.SUPPORTED_EXTENSIONS:
            raise ValueError(f"Unsupported file type: {path.suffix}. Use .pdf or .txt")

        if path.suffix.lower() == ".pdf":
            loader = PyPDFLoader(str(path))
        else:
            loader = TextLoader(str(path), encoding="utf-8")

        return loader.load()

    def load_from_bytes(self, content: bytes, filename: str) -> List[Document]:
        """Load document from in-memory bytes (e.g. uploaded file)."""
        suffix = Path(filename).suffix.lower()
        if suffix not in self.SUPPORTED_EXTENSIONS:
            raise ValueError(f"Unsupported file type: {suffix}. Use .pdf or .txt")

        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(content)
            tmp_path = tmp.name
        try:
            return self.load_file(tmp_path)
        finally:
            Path(tmp_path).unlink(missing_ok=True)
