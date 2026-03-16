"""
RAG Assistant pipeline: LangChain + OpenAI embeddings + Pinecone.

Steps:
  1. Load documents (PDF/text)
  2. Split into chunks
  3. Generate embeddings (OpenAI)
  4. Store in Pinecone
  5. Retrieve relevant chunks for a query
  6. Send context + question to LLM
  7. Return the answer
"""
import uuid
from typing import List, Optional

from langchain_core.documents import Document
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config import get_settings
from app.rag.vector_store.pinecone_store import add_documents, similarity_search


# --- Step 1: Load documents ---
def load_documents(content: bytes, filename: str) -> List[Document]:
    """Load PDF or text file from bytes into LangChain Documents."""
    from app.rag.loaders import DocumentLoader
    loader = DocumentLoader()
    return loader.load_from_bytes(content, filename)


# --- Step 2: Split into chunks ---
def split_documents(documents: List[Document]) -> List[Document]:
    """Split documents into smaller chunks for embedding."""
    s = get_settings()
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=s.chunk_size,
        chunk_overlap=s.chunk_overlap,
        separators=["\n\n", "\n", " ", ""],
    )
    return splitter.split_documents(documents)


# --- Step 3 & 4: Embed and store in Pinecone ---
def embed_and_store(chunks: List[Document], namespace: Optional[str] = None, ids: Optional[List[str]] = None) -> None:
    """Generate embeddings (OpenAI) and store chunks in Pinecone."""
    add_documents(chunks, namespace=namespace, ids=ids)


# --- Step 5: Retrieve relevant chunks ---
def retrieve(query: str, k: Optional[int] = None, namespace: Optional[str] = None) -> List[Document]:
    """Retrieve top-k most relevant chunks from Pinecone for the query."""
    return similarity_search(query, k=k, namespace=namespace)


# --- Step 6 & 7: Build prompt, call LLM, return answer ---
def generate(question: str, context_docs: List[Document]) -> str:
    """Send context + question to LLM and return the answer."""
    s = get_settings()
    context = "\n\n---\n\n".join(doc.page_content for doc in context_docs)
    system = "Answer based only on the context below. If the context doesn't contain the answer, say so. Do not make up information."
    user_content = f"Context:\n{context}\n\nQuestion: {question}"

    llm = ChatOpenAI(model=s.openai_chat_model, openai_api_key=s.openai_api_key, temperature=0.2)
    response = llm.invoke([SystemMessage(content=system), HumanMessage(content=user_content)])
    return response.content if hasattr(response, "content") else str(response)


# --- Ingest: 1 → 2 → 3 & 4 ---
def ingest(content: bytes, filename: str, namespace: Optional[str] = None) -> tuple[str, int]:
    """
    Full ingest pipeline: load → split → embed → store in Pinecone.
    Returns (document_id, number of chunks indexed).
    """
    docs = load_documents(content, filename)
    chunks = split_documents(docs)
    if not chunks:
        return str(uuid.uuid4()), 0
    doc_id = str(uuid.uuid4())
    for i, c in enumerate(chunks):
        c.metadata.setdefault("document_id", doc_id)
        c.metadata.setdefault("filename", filename)
    ids = [f"{doc_id}_{i}" for i in range(len(chunks))]
    embed_and_store(chunks, namespace=namespace, ids=ids)
    return doc_id, len(chunks)


# --- Query: 5 → 6 & 7 ---
def query(question: str, namespace: Optional[str] = None, top_k: Optional[int] = None) -> tuple[str, List[Document]]:
    """
    Full RAG query: retrieve relevant chunks → send context + question to LLM → return answer.
    Returns (answer, source_documents).
    """
    context_docs = retrieve(question, k=top_k, namespace=namespace)
    if not context_docs:
        return (
            "Aucun document pertinent trouvé. Veuillez d'abord uploader des documents (PDF ou TXT) via /api/documents/upload.",
            [],
        )
    answer = generate(question, context_docs)
    return answer, context_docs
