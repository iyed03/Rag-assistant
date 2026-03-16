"""API route modules."""
from fastapi import APIRouter

from . import chat, documents

api_router = APIRouter(prefix="/api", tags=["api"])
api_router.include_router(chat.router, prefix="/chat", tags=["chat"])
api_router.include_router(documents.router, prefix="/documents", tags=["documents"])
