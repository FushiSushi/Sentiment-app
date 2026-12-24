"""Routes du RAG, à inclure dans l'application FastAPI : /v1/rag/stats, /v1/rag/ask, /v1/rag/ingest.

L'application doit créer le pipeline une fois, au démarrage : app.state.rag = RagPipeline().
"""
from __future__ import annotations

from threading import Lock
from typing import TYPE_CHECKING

from fastapi import APIRouter, Request

if TYPE_CHECKING:
    from rag.generate import RagPipeline
from rag.schemas import RagRequest, RagResponse

router = APIRouter(prefix="/v1/rag", tags=["rag"])


_initialisation = Lock()


def _pipeline(request: Request) -> RagPipeline:
    # Charge le modèle au premier accès au RAG pour garder l API de sentiment disponible.
    with _initialisation:
        if not hasattr(request.app.state, "rag"):
            from rag.generate import RagPipeline

            request.app.state.rag = RagPipeline()
        return request.app.state.rag


@router.get("/stats")
def stats(request: Request) -> dict:
    """État de l'index et du modèle vus par l'API."""
    return _pipeline(request).stats()


@router.post("/ask", response_model=RagResponse)
def ask(req: RagRequest, request: Request) -> RagResponse:
    """Question -> réponse citée, ou abstention."""
    return _pipeline(request).ask(req.question, tp=req.tp, k=req.k)


@router.post("/ingest")
def ingest(request: Request) -> dict:
    """Réingère le corpus dans l'index déjà ouvert (sans le vider)."""
    from rag.ingest import ingerer

    return {"chunks": ingerer(col=_pipeline(request).retriever.col, verbeux=False)}
