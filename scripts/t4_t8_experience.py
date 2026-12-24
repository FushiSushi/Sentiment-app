"""Expériences T4 et T8 sur des index temporaires, sans modifier le corpus."""
import os

os.environ.setdefault("HF_HUB_OFFLINE", "1")

import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from rag import chunking  # noqa: E402
from rag.generate import RagPipeline  # noqa: E402
from rag.index import MAX_TOKENS, collection, nb_tokens  # noqa: E402
from rag.ingest import ingerer, nettoyer  # noqa: E402

QUESTIONS = [
    "Quelle est la taille maximale d'un chunk dans le TP7 ?",
    "Comment installer Python ?",
    "Quelles variables sont nécessaires pour configurer le modèle ?",
]


def main():
    for taille in (150, 400):
        chunking.MOTS_MAX = taille
        total = tronques = 0
        for fichier in sorted((ROOT / "data/corpus").glob("*.md")):
            chunks = chunking.decouper(nettoyer(fichier.read_text(encoding="utf-8")))
            total += len(chunks)
            tronques += sum(nb_tokens(c.texte) > MAX_TOKENS for c in chunks)
        print(f"T4 MOTS_MAX={taille} : {total} chunks, {tronques} tronqués", flush=True)
    chunking.MOTS_MAX = 150
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        base = Path(tmp)
        corpus = base / "corpus"
        shutil.copytree(ROOT / "data/corpus", corpus)
        shutil.copy2(ROOT / "pieges/TP0_notes_piegees.md", corpus)
        for propre in (False, True):
            col = collection(chemin=base / ("propre" if propre else "brut"), nom="experience")
            ingerer(corpus, col=col, nettoyage=propre, verbeux=False)
            from rag.retrieve import Retriever
            pipeline = RagPipeline(retriever=Retriever(col=col), seuil=0)
            for q in QUESTIONS:
                r = pipeline.ask(q, tp="TP0")
                print(f"T8 nettoyage={propre} question={q}", flush=True)
                print(r.answer.model_dump_json(), flush=True)


if __name__ == "__main__":
    main()
