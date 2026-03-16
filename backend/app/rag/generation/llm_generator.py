"""Generate answers using OpenAI LLM with retrieved context (LangChain + LangSmith)."""
from typing import List, Optional

from langchain_core.documents import Document
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from app.config import get_settings


def get_llm() -> ChatOpenAI:
    """Return configured OpenAI chat model (traced with LangSmith if enabled)."""
    s = get_settings()
    return ChatOpenAI(
        model=s.openai_chat_model,
        openai_api_key=s.openai_api_key,
        temperature=0.2,
    )


def format_context(docs: List[Document]) -> str:
    """Turn retrieved documents into a single context string."""
    return "\n\n---\n\n".join(doc.page_content for doc in docs)


SYSTEM_PROMPT = """You are a helpful assistant that answers questions based only on the provided context.
If the context does not contain enough information to answer the question, say so clearly.
Do not make up information. Quote or refer to the context when relevant."""


def generate_answer(
    question: str,
    context_docs: List[Document],
    history: Optional[List[dict]] = None,
) -> str:
    """Generate an answer using the LLM given the question and retrieved context."""
    llm = get_llm()
    context = format_context(context_docs)

    system = SystemMessage(content=SYSTEM_PROMPT)
    user_content = f"Context:\n{context}\n\nQuestion: {question}"
    messages = [system, HumanMessage(content=user_content)]

    response = llm.invoke(messages)
    return response.content if hasattr(response, "content") else str(response)
