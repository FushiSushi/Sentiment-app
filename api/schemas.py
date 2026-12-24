
"""Schemas de validation des requêtes et réponses de l'API."""

from typing import Literal

from pydantic import BaseModel, Field, field_validator

Label = Literal["POSITIVE", "NEGATIVE", "INDETERMINE"]


class PredictRequest(BaseModel):
    text: str = Field(min_length=1, max_length=2000)

    @field_validator("text")
    @classmethod
    def texte_non_vide(cls, valeur: str) -> str:
        if not valeur.strip():
            raise ValueError("Le texte ne doit pas être vide ou composé uniquement d'espaces.")
        return valeur


class PredictResponse(BaseModel):
    label: Label
    score: float = Field(ge=0, le=1)
