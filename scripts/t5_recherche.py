"""T5 : afficher les passages retrouvés pour une question."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rag.retrieve import Retriever


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question")
    parser.add_argument("-k", type=int, default=4)
    parser.add_argument("--tp")
    args = parser.parse_args()
    if args.k < 1:
        parser.error("k doit être positif")
    hits = Retriever().search(args.question, k=args.k, tp=args.tp)
    for i, hit in enumerate(hits, 1):
        print(f"[{i}] score={hit.score:.4f} | {hit.source} | {hit.section}")
        print(hit.texte, "\n")
    if not hits:
        print("Aucun passage. Vérifiez l'ingestion du corpus.")


if __name__ == "__main__":
    main()
