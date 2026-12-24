"""Interface de consultation des avis clients."""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from sentiment_app.predict import predict  # noqa: E402

st.set_page_config(page_title="Carnet d’avis · Sentiment-app", layout="wide")
css = (Path(__file__).parent / "style.css").read_text(encoding="utf-8")
st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)

st.markdown(
    """
    <div class="carnet-header">
      <div class="carnet-brand"><span class="carnet-mark" aria-hidden="true">K</span>
      <span>Sentiment-app</span></div>
      <span class="carnet-context">Le carnet de Kholoud</span>
    </div>
    <div class="carnet-intro">
    <div class="carnet-kicker">UN MOT COMPTE</div>
      <h1>Carnet d’avis</h1>
      <p>Un avis court mérite aussi une lecture juste. Si le modèle hésite, il le dit.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

avis, fichiers, aide = st.tabs(["Analyse d’un avis", "Import CSV", "Mode d’emploi"])

with avis:
    saisie, resultat = st.columns([1.35, 1], gap="large")
    with saisie:
        st.markdown('<div class="section-label">01 / SAISIE</div>', unsafe_allow_html=True)
        st.subheader("Votre avis")
        with st.form("analyse_avis"):
            texte = st.text_area(
                "Texte de l’avis",
                placeholder="Ex. Livraison rapide, produit conforme…",
                height=170,
                max_chars=2000,
            )
            lancer = st.form_submit_button("Analyser l’avis", type="primary")
        st.markdown(
            '<div class="language-note"><span>Repère</span>'
            '<p>« Content » est positif. « Pas content » ne l’est pas.</p></div>',
            unsafe_allow_html=True,
        )
        if lancer:
            if not texte.strip():
                st.warning("Saisissez un avis avant de lancer l’analyse.")
            else:
                try:
                    st.session_state["analyse_resultat"] = predict(texte)
                except (FileNotFoundError, ValueError) as exc:
                    st.error(str(exc))

    with resultat:
        st.markdown('<div class="section-label">02 / LECTURE</div>', unsafe_allow_html=True)
        st.subheader("Résultat")
        r = st.session_state.get("analyse_resultat")
        if r:
            titres = {
                "positive": "Positif",
                "negative": "Négatif",
                "indetermine": "Indéterminé",
            }
            label = r["label"]
            classe = label if label in titres else "indetermine"
            st.markdown(
                f'<div class="result-card {classe}"><span>Sentiment détecté</span>'
                f'<strong>{titres[classe]}</strong></div>',
                unsafe_allow_html=True,
            )
            st.markdown(f"**Confiance du modèle** · {r['score']:.0%}")
            st.progress(r["score"])
            if label == "indetermine":
                st.warning("À vérifier par un agent.")
            st.caption("Résultat de la dernière analyse.")
        else:
            st.markdown(
                '<div class="empty-card"><span>En attente</span>'
                '<p>Le sentiment et le niveau de confiance apparaîtront ici après l’analyse.</p></div>',
                unsafe_allow_html=True,
            )

with fichiers:
    st.markdown('<div class="section-label">IMPORT</div>', unsafe_allow_html=True)
    st.subheader("Analyser un fichier")
    st.write("Importez un fichier CSV avec une colonne **texte** contenant les avis.")
    fichier = st.file_uploader("Fichier CSV", type=["csv"])
    if fichier is not None:
        try:
            df = pd.read_csv(fichier)
            if "texte" not in df.columns:
                st.error("La colonne « texte » est absente du fichier.")
            elif df.empty:
                st.warning("Le fichier ne contient aucun avis.")
            elif st.button("Analyser le fichier", type="primary"):
                resultats = []
                barre = st.progress(0)
                for i, valeur in enumerate(df["texte"].fillna("").astype(str)):
                    try:
                        resultats.append(predict(valeur) if valeur.strip()
                                         else {"label": "erreur", "score": 0.0})
                    except (ValueError, FileNotFoundError):
                        resultats.append({"label": "erreur", "score": 0.0})
                    barre.progress((i + 1) / len(df))
                df = df.copy()
                df["sentiment"] = [r["label"] for r in resultats]
                df["confiance"] = [r["score"] for r in resultats]
                st.session_state["resultats_csv"] = df
        except (pd.errors.ParserError, pd.errors.EmptyDataError, UnicodeDecodeError) as exc:
            st.error(f"Impossible de lire le fichier : {exc}")

    if "resultats_csv" in st.session_state:
        df = st.session_state["resultats_csv"]
        st.subheader("Résultats de l’import")
        st.caption(f"{len(df)} avis analysés")
        st.bar_chart(df["sentiment"].value_counts())
        st.dataframe(
            df.sort_values("sentiment", key=lambda col: col.map(
                {"negative": 0, "indetermine": 1, "positive": 2}
            ).fillna(3)),
            use_container_width=True,
        )
        st.download_button(
            "Télécharger les résultats CSV",
            data=df.to_csv(index=False).encode("utf-8-sig"),
            file_name="resultats_sentiments.csv",
            mime="text/csv",
        )

with aide:
    st.markdown('<div class="section-label">GUIDE</div>', unsafe_allow_html=True)
    st.subheader("Mode d’emploi")
    st.markdown(
        """
        1. Saisissez un avis ou importez un fichier CSV.
        2. Lancez l’analyse pour obtenir le sentiment et la confiance du modèle.
        3. Vérifiez les avis indéterminés. Le modèle s’abstient lorsque sa confiance est inférieure à 60 %.
        """
    )

st.markdown(
    '<div class="carnet-footer"><span class="footer-signature">Kholoud</span>'
    '<span>·</span> Carnet personnel d’analyse des avis</div>',
    unsafe_allow_html=True,
)
