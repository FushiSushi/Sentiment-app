"""API FastAPI pour l'analyse de sentiment."""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request

from api.model import SentimentClassifier
from api.rag_router import router as rag_router
from api.schemas import PredictRequest, PredictResponse


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Charge le modèle au démarrage de l'API."""
    app.state.model = SentimentClassifier()
    yield


app = FastAPI(title="API Analyse de sentiment", lifespan=lifespan)
app.include_router(rag_router)


@app.get("/health")
def health(request: Request) -> dict[str, str]:
    """Vérifie que l'API répond et que le modèle est disponible."""
    model = getattr(request.app.state, "model", None)
    if model is None:
        raise HTTPException(status_code=503, detail="Modèle non chargé")
    return {"status": "ok", "model": "TP2 - sentiment.joblib"}


@app.post("/predict", response_model=PredictResponse)
def predire(avis: PredictRequest, request: Request) -> PredictResponse:
    """Prédit le sentiment, ou s'abstient si la confiance est faible."""
    model = getattr(request.app.state, "model", None)
    if model is None:
        raise HTTPException(status_code=503, detail="Modèle non chargé")

    try:
        resultat = model.predict(avis.text)
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Erreur interne du modèle") from exc

    return PredictResponse(label=resultat["label"], score=resultat["score"])


if __name__ == "__main__":  # pragma: no cover
    import uvicorn

    uvicorn.run("api.main:app", reload=True)
