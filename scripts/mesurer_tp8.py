"""Mesure les contrôles TP8 avec Docker. Travaille dans tp8/.runs."""
import shutil
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / "tp8"
RUN = KIT / ".runs" / "mesures"


def main():
    if RUN.exists():
        raise SystemExit(f"Le dossier {RUN} existe déjà. Renommez-le avant une nouvelle mesure.")
    RUN.mkdir(parents=True)
    for nom in ("pipeline.py", "lancer.py"):
        shutil.copy2(KIT / nom, RUN / nom)
    shutil.copytree(KIT / "data", RUN / "data")
    final = (KIT / "pipeline.py").read_text(encoding="utf-8-sig")
    initial = final[:final.index("@dsl.component(base_image=IMAGE)\ndef signaler_refus")]
    initial += final[final.index('@dsl.pipeline(name="sentiment-app")'):]
    initial = initial.replace("[1, 2, 3, 4]", "[1, 2, 3]")
    initial = initial.replace(
        '    with dsl.Else():\n        signaler_refus(f1=choix.outputs["Output"], seuil=seuil)\n', ""
    )
    (RUN / "pipeline.py").write_text(initial, encoding="utf-8")
    with (ROOT / "docs" / "TP8_mesures.txt").open("w", encoding="utf-8") as journal:
        def lancer(label, *args):
            cmd = ["docker", "run", "--rm", "-v", f"{RUN}:/app", "tp8-kfp", "python", *args]
            debut = time.perf_counter()
            r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
            duree = time.perf_counter() - debut
            print(label, round(duree, 2), "s", flush=True)
            print(f"\n{label} — {duree:.2f} s (Docker inclus), code {r.returncode}", file=journal)
            print(r.stdout, r.stderr, file=journal, flush=True)
            if (RUN / "journal.txt").exists() and args[0] == "lancer.py":
                shutil.copy2(RUN / "journal.txt", RUN / f"{label}.txt")
            if r.returncode:
                raise SystemExit(f"Échec de {label}, voir docs/TP8_mesures.txt")

        lancer("T1", "lancer.py", "0.80")
        lancer("T2", "pipeline.py")
        shutil.copy2(RUN / "pipeline.yaml", RUN / "initial.yaml")
        lancer("T3", "lancer.py", "0.85")
        lancer("T4a", "lancer.py", "0.80", "--cache")
        lancer("T4b", "lancer.py", "0.80", "--cache")
        (RUN / "pipeline.py").write_text(final, encoding="utf-8")
        lancer("T4c", "lancer.py", "0.80", "--cache")
        lancer("T5refus", "lancer.py", "0.85")
        lancer("T5promotion", "lancer.py", "0.80")
        lancer("T5compile", "pipeline.py")
        for nom in ("initial.yaml", "pipeline.yaml"):
            lignes = (RUN / nom).read_text(encoding="utf-8").splitlines()
            print(nom, "images", sum("image:" in ligne for ligne in lignes),
                  "conditions", sum("condition:" in ligne for ligne in lignes), file=journal)


if __name__ == "__main__":
    main()
