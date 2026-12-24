#!/usr/bin/env python
"""Prédiction unitaire : la fonction que l'API appellera.

Usage :
  python -m sentiment_app.predict "Livraison rapide, très satisfait"
  >>> from sentiment_app.predict import predict ; predict("texte")
"""
import os
import sys
from functools import lru_cache
from pathlib import Path
from typing import TypedDict

import joblib

RACINE = Path(__file__).resolve().parents[1]
DEFAULT_MODELE = RACINE / "models" / "sentiment.joblib"
MODELE = DEFAULT_MODELE
SEUIL_ABSTENTION = 0.60


def chemin_modele() -> Path:
    env_path = os.environ.get("SENTIMENT_MODELE")
    if env_path:
        return Path(env_path)
    current_modele = globals().get("MODELE")
    if current_modele is not None:
        return Path(current_modele)
    return DEFAULT_MODELE


class Prediction(TypedDict):
    label: str
    score: float


@lru_cache(maxsize=1)
def charger_modele():
    """Chargé une seule fois par processus, pas à chaque appel."""
    modele_path = chemin_modele()
    if not modele_path.exists():
        raise FileNotFoundError(
            f"modèle introuvable : {modele_path}. "
            "Lancez python src/train.py, ou indiquez son chemin dans la variable SENTIMENT_MODELE"
        )
    return joblib.load(modele_path)


def predict(texte: str) -> Prediction:
    """Renvoie le sentiment ou 'indetermine' si la confiance est faible."""
    if not isinstance(texte, str) or not texte.strip():
        raise ValueError("texte vide")
    pipeline = charger_modele()
    probabilites = pipeline.predict_proba([texte])[0]
    score = float(probabilites.max())
    etiquette = (
        str(pipeline.classes_[probabilites.argmax()])
        if score >= SEUIL_ABSTENTION else "indetermine"
    )
    return {"label": etiquette, "score": round(score, 4)}


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    resultat = predict(" ".join(sys.argv[1:]))
    print(f"{resultat['label']} (confiance {resultat['score']:.0%})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
