"""Tests d'intégration : l'API telle qu'elle tourne vraiment (TP4, étape D).

Les tests du TP3 vérifient des réponses ; ceux-ci vérifient le démarrage de l'API
et son comportement quand le modèle manque ou tombe en panne.
"""
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.main import app

MODELE = Path(__file__).resolve().parents[1] / "models" / "sentiment.joblib"
pytestmark = pytest.mark.skipif(not MODELE.exists(), reason="modèle non produit : python src/train.py")


def test_demarrage_reel_charge_le_modele():
    """D.1 : un client ouvert par « with » exécute le lifespan."""
    with TestClient(app) as client:
        reponse = client.get("/health")
    assert reponse.status_code == 200
    assert "TP2" in reponse.json()["model"]


def test_modele_absent_refuse_demarrage(monkeypatch):
    """D.2 : si le fichier modèle n'existe pas, l'API refuse de démarrer."""
    import src.predict as predict_module
    from src.predict import charger_modele

    monkeypatch.setattr(predict_module, "MODELE", Path("models/fichier_inexistant.joblib"))
    charger_modele.cache_clear()

    try:
        with pytest.raises(FileNotFoundError):
            with TestClient(app):
                pass
    finally:
        charger_modele.cache_clear()


def test_modele_non_charge_repond_503(monkeypatch):
    """D.3 : l'API démarrée, modèle retiré de app.state, 503 sur /health et /predict."""
    with TestClient(app) as client:
        monkeypatch.setattr(app.state, "model", None)

        reponse_health = client.get("/health")
        assert reponse_health.status_code == 503
        assert reponse_health.json()["detail"] == "Modèle non chargé"

        reponse_predict = client.post("/predict", json={"text": "Superbe produit"})
        assert reponse_predict.status_code == 503
        assert reponse_predict.json()["detail"] == "Modèle non chargé"


class ModeleEnPanne:
    """Simulateur d'un modèle qui plante en pleine requête."""

    def __init__(self, exception: Exception):
        self.exception = exception

    def predict(self, texte: str):
        raise self.exception


@pytest.mark.parametrize(
    "exception",
    [RuntimeError("panne matérielle"), ValueError("bug interne")],
    ids=["runtime-error", "value-error"],
)
def test_modele_en_panne_repond_500(monkeypatch, exception):
    """D.4 : predict lève RuntimeError ou ValueError -> 500 sans message interne."""
    with TestClient(app) as client:
        monkeypatch.setattr(app.state, "model", ModeleEnPanne(exception))
        reponse = client.post("/predict", json={"text": "Superbe produit"})

        assert reponse.status_code == 500
        assert "panne matérielle" not in reponse.text
        assert "bug interne" not in reponse.text
        assert reponse.json()["detail"] == "Erreur interne du modèle"


def test_classes_inattendues_refuse_demarrage(monkeypatch):
    """E.3 : si le modèle a des classes inconnues, l'API refuse de démarrer."""

    class PipelineInattendu:
        classes_ = ["inconnue_a", "inconnue_b"]

    monkeypatch.setattr("api.model.charger_modele", lambda: PipelineInattendu())

    with pytest.raises(ValueError, match="Classe inconnue"):
        with TestClient(app):
            pass


def test_sentiment_classifier_texte_vide():
    """Vérifie que SentimentClassifier refuse un texte vide en direct."""
    from api.model import SentimentClassifier

    classifier = SentimentClassifier()
    with pytest.raises(ValueError, match="texte vide"):
        classifier.predict("   ")

