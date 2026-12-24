
"""Modèle de prédiction et logique métier pour l'API."""

from typing import Any, Literal, TypedDict

from api.schemas import Label
from sentiment_app.predict import SEUIL_ABSTENTION, charger_modele

CORRESPONDANCE_LABELS: dict[str, Literal["POSITIVE", "NEGATIVE"]] = {
    "positive": "POSITIVE",
    "negative": "NEGATIVE",
}


class PredictionResult(TypedDict):
    label: Label
    score: float


class SentimentClassifier:
    """Classe encapsulant le modèle et la règle d'abstention."""

    def __init__(self, pipeline: Any = None) -> None:
        self.pipeline: Any = pipeline if pipeline is not None else charger_modele()
        self._verifier_classes()

    def _verifier_classes(self) -> None:
        classes = getattr(self.pipeline, "classes_", None)
        if classes is not None:
            for classe in classes:
                if classe not in CORRESPONDANCE_LABELS:
                    raise ValueError(f"Classe inconnue dans le modèle : {classe}")

    def predict(self, texte: str) -> PredictionResult:
        if not isinstance(texte, str) or not texte.strip():
            raise ValueError("texte vide")

        probas = self.pipeline.predict_proba([texte])[0]
        score = float(probas.max())

        if score < SEUIL_ABSTENTION:
            return {"label": "INDETERMINE", "score": round(score, 4)}

        classe = str(self.pipeline.classes_[probas.argmax()])
        label: Label = CORRESPONDANCE_LABELS.get(classe, "INDETERMINE")

        return {"label": label, "score": round(score, 4)}


def load_model() -> SentimentClassifier:
    """Charge le modèle et retourne le classifieur utilisé par la CLI."""
    return SentimentClassifier()
