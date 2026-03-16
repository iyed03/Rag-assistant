from fastapi import APIRouter, HTTPException

from app.rag.pipeline import ask_question

router = APIRouter()


def _handle_api_error(e: Exception) -> HTTPException:
    err_msg = str(e)
    if "429" in err_msg or "quota" in err_msg.lower() or "RateLimit" in str(type(e).__name__):
        return HTTPException(
            status_code=503,
            detail="Quota OpenAI dépassé. Vérifiez votre plan et facturation sur platform.openai.com",
        )
    if "api_key" in err_msg.lower() or "authentication" in err_msg.lower():
        return HTTPException(status_code=503, detail="Clé API OpenAI invalide ou manquante.")
    return HTTPException(status_code=500, detail=f"Erreur RAG: {err_msg}")


@router.get("/ask")
def ask(question: str):
    try:
        answer = ask_question(question)
        return {"question": question, "answer": answer}
    except HTTPException:
        raise
    except Exception as e:
        raise _handle_api_error(e) from e
