"""Mesures reproductibles du TP7. Les appels au modèle nécessitent Ollama."""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
env = dict(os.environ, HF_HUB_OFFLINE="1", PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
out = ROOT / "docs" / "TP7_mesures.txt"
commands = [
    ["verif_tp7.py"],
    ["scripts/t1_appel.py"],
    ["scripts/t2_json.py"],
    ["scripts/t3_similarites.py"],
    ["scripts/t5_recherche.py", "Quelle est la capitale de l'Australie?", "-k", "1"],
    ["-m", "rag.eval", "--recherche"],
    ["-m", "pytest", "-q", "tests/test_rag.py"],
    ["-m", "rag.eval"],
]
with out.open("w", encoding="utf-8") as f:
    for cmd in commands:
        print("python", *cmd, file=f, flush=True)
        print("Exécution", *cmd, flush=True)
        try:
            r = subprocess.run([sys.executable, *cmd], env=env, capture_output=True,
                               text=True, encoding="utf-8", errors="replace", timeout=2400)
            print(r.stdout, r.stderr, f"Code de sortie : {r.returncode}", file=f, flush=True)
        except subprocess.TimeoutExpired:
            print("Délai dépassé", file=f, flush=True)
