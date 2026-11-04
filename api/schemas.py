"""Schemas de validation des requêtes et réponses de l'API."""

from typing import Literal

from pydantic import BaseModel, Field, field_validator

Label = Literal["POSITIVE", "NEGATIVE", "INDETERMINE"]


class PredictRequest(BaseModel):
    text: str = Field(
        min_length=1,
        max_length=2000,
        description="Texte de l'avis client à analyser (1 à 2000 caractères).",
    )

    @field_validator("text")
    @classmethod
    def texte_non_vide(cls, valeur: str) -> str:
        if not valeur.strip():
            raise ValueError("Le texte ne doit pas être vide ou composé uniquement d'espaces.")
        return valeur


class PredictResponse(BaseModel):
    label: Label = Field(description="Verdict de sentiment : POSITIVE, NEGATIVE ou INDETERMINE.")
    score: float = Field(ge=0, le=1, description="Score de confiance du modèle entre 0 et 1.")
