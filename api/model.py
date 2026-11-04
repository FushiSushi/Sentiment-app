"""Modèle de prédiction et logique métier pour l'API (TP4)."""

from typing import Any, Literal, TypedDict

from api.schemas import Label
from src.predict import charger_modele

SEUIL_ABSTENTION: float = 0.60

CORRESPONDANCE_LABELS: dict[str, Literal["POSITIVE", "NEGATIVE"]] = {
    "positive": "POSITIVE",
    "negative": "NEGATIVE",
}


class PredictionResult(TypedDict):
    label: Label
    score: float


class SentimentClassifier:
    """Classe encapsulant le modèle scikit-learn et la règle d'abstention."""

    def __init__(self, pipeline: Any = None) -> None:
        self.pipeline: Any = pipeline if pipeline is not None else charger_modele()
        self._verifier_classes()

    def _verifier_classes(self) -> None:
        """Vérifie au démarrage que les classes du modèle sont connues."""
        classes = getattr(self.pipeline, "classes_", None)
        if classes is not None:
            for c in classes:
                if c not in CORRESPONDANCE_LABELS:
                    raise ValueError(f"Classe inconnue dans le modèle: {c}")

    def predict(self, texte: str) -> PredictionResult:
        """Prédit le sentiment d'un texte ou s'abstient si la confiance est trop faible."""
        if not isinstance(texte, str) or not texte.strip():
            raise ValueError("texte vide")

        probas = self.pipeline.predict_proba([texte])[0]
        score = float(probas.max())

        if score < SEUIL_ABSTENTION:
            return {"label": "INDETERMINE", "score": round(score, 4)}

        classe_predite = str(self.pipeline.classes_[probas.argmax()])
        label: Label = CORRESPONDANCE_LABELS.get(classe_predite, "INDETERMINE")
        return {"label": label, "score": round(score, 4)}

