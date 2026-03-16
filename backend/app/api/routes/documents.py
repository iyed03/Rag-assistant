from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.rag import minimal_rag

router = APIRouter()

ALLOWED_EXTENSIONS = {".pdf", ".txt"}


def _handle_api_error(e: Exception) -> HTTPException:
    err_msg = str(e)
    if "429" in err_msg or "quota" in err_msg.lower() or "RateLimit" in str(type(e).__name__):
        return HTTPException(
            status_code=503,
            detail="Quota OpenAI dépassé. Vérifiez votre plan et facturation sur platform.openai.com",
        )
    if "api_key" in err_msg.lower() or "authentication" in err_msg.lower():
        return HTTPException(status_code=503, detail="Clé API OpenAI invalide ou manquante.")
    return HTTPException(status_code=500, detail=f"Erreur lors de l'indexation: {err_msg}")


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """Upload a PDF or text file: load → split → embed → store in Pinecone."""
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(400, f"Type de fichier non supporté. Utilisez: {', '.join(ALLOWED_EXTENSIONS)}")

    try:
        content = await file.read()
        doc_id, chunks_indexed = minimal_rag.ingest(content, file.filename or "document")
    except Exception as e:
        raise _handle_api_error(e) from e

    return {
        "document_id": doc_id,
        "filename": file.filename or "document",
        "chunks_indexed": chunks_indexed,
        "status": "indexed",
    }
