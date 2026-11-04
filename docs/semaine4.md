# Semaine 4 : tests approfondis et qualité, notes du binôme

> Une à deux pages. Uniquement des chiffres issus de VOS exécutions.

## 1. Couverture

- **Avant (étape A)** : Couverture globale de `api/` à **77 %** (64 % sur `api/main.py`, 100 % sur `api/schemas.py`). Lignes jamais exécutées dans `main.py` : 23-28 et 37-42.
- **Pour chacune, le comportement qu'aucun test ne vérifiait** :
  - Lignes 23-26 (`FileNotFoundError`) : Le cas où le fichier modèle est absent ou inaccessible sur le disque au moment de la prédiction (réponse 503 attendue).
  - Lignes 27-30 (`Exception`) : Le cas où le modèle ou son code subit un plantage inattendu en cours d'exécution (réponse 500 attendue).
  - Lignes 37-42 : L'attribution des verdicts effectifs `POSITIVE`, `NEGATIVE` et `INDETERMINE` selon les seuils lors de vraies requêtes (seuls les cas d'erreur de schéma avaient été testés).
- **Après (étape D)** : **100.00 %** de couverture sur l'ensemble du package `api/` (`api/main.py` : 100 %, `api/model.py` : 100 %, `api/schemas.py` : 100 %). Ligne exclue de la mesure : le bloc `if __name__ == "__main__":` dans `api/main.py` avec `# pragma: no cover`, car ce bloc n'est exécuté que lors d'un lancement direct en ligne de commande (`python -m api.main`) et non par le serveur ASGI ou les tests d'intégration via `TestClient`.

## 2. Défauts trouvés

| Symptôme | Test qui l'a révélé | Correction |
| --- | --- | --- |
| `{"text": "   "}` passait la validation Pydantic (longueur = 3) et provoquait une `ValueError` interne renvoyant un 422 sous forme de chaîne brute au lieu d'une liste d'erreurs standard FastAPI. | `test_frontieres_du_contrat[texte-espaces]` et `test_tout_texte_fait_de_blancs_est_refuse` (`tests/test_limites.py`) | Ajout d'un validateur `@field_validator("text")` dans `api/schemas.py` avec `valeur.strip()`, refusant immédiatement le texte vide ou composé d'espaces sous la forme standard de FastAPI. |
| Un texte constitué de mots inventés recevait un verdict arbitraire (`NEGATIVE`) avec une confiance proche du hasard (51.6 %, correspondant au terme de biais/intercept de la régression logistique). | Contrôle T24 (requête sur mots inventés) | Introduction de `SEUIL_ABSTENTION = 0.60` dans `api/model.py` qui renvoie le verdict `INDETERMINE` dès que la confiance maximale est inférieure au seuil. |
| Si le modèle levait une `ValueError("bug interne")`, l'API répondait 422 au lieu de 500 et laissait fuiter le message interne dans la réponse. | `test_modele_en_panne_repond_500[value-error]` (`tests/test_integration.py`) | Suppression de l'interception de `ValueError` pour renvoyer 422 dans `api/main.py` (le schéma garantissant le contrat en amont) et capture générique en 500 avec message opaque. |
| Le modèle pouvait charger un pipeline avec des classes inconnues sans lever d'erreur, risquant de propager des étiquettes invalides. | `test_classes_inattendues_refuse_demarrage` (`tests/test_integration.py`) | Vérification explicite des classes du modèle au démarrage dans `SentimentClassifier._verifier_classes()`, refusant de démarrer si une classe inconnue est présente. |
| Le contrat de retour de prédiction n'était pas vérifié statiquement par `mypy` car `predict()` renvoyait un `dict` non typé (`Any`), et `.upper()` renvoyait un type `str` trop permissif. | Analyse statique `mypy api` (étape E) | Typage strict avec `TypedDict` pour `PredictionResult` et dictionnaire de correspondance explicite `CORRESPONDANCE_LABELS` typé avec `Literal["POSITIVE", "NEGATIVE"]`. |

## 3. Seuil d'abstention

- **Deux ou trois points de la courbe (`python src/courbe_seuil.py`)** sur le jeu de test (58 avis) :
  - **Seuil 0.50** : répond à 58 avis (100 %), exactitude **0.879**, 7 erreurs, 0 vers un humain.
  - **Seuil 0.60** : répond à 42 avis (72 %), exactitude **0.952**, 2 erreurs, 16 vers un humain.
  - **Seuil 0.70** : répond à 37 avis (64 %), exactitude **1.000**, 0 erreur, 21 vers un humain.
- **Seuil retenu** : **0.60** ; **part des avis envoyés à un humain** : **28 %** (16 avis sur 58) ; **justification** : Le seuil de 0.60 permet de supprimer la majorité des erreurs du modèle (5 erreurs évitées sur 7, l'exactitude grimpant de 87.9 % à 95.2 %) tout en maintenant un taux d'automatisation élevé (72 % des requêtes traitées sans intervention humaine). Un seuil supérieur (ex. 0.70) éliminerait toutes les erreurs mais rejetterait plus d'un tiers des avis (36 %), ce qui serait trop coûteux pour les équipes opérationnelles.

## 4. Jeu d'or

- **Bilan (`python src/bilan_jeu_or.py`)** :
  - Avis total : 20 (dont 7 difficiles : négation, ironie, avis mitigé, domaine différent).
  - Justes : **16**
  - Abstentions : **2**
  - Erreurs franches déclarées : **2** (marquées en `xfail(strict=True)`)
- **Ce que ces chiffres disent du modèle** :
  Le modèle TF-IDF associé à une régression logistique est très performant sur les expressions directes et franches (16 avis justes). En revanche, reposant sur une simple somme de présences de mots et n-grammes, il est structurellement incapable d'appréhender l'inversion de polarité due à l'ironie (ex: *"Arrivé cassé, bravo pour cet emballage soigné et impeccable"*) ou aux négations complexes (ex: *"Ce n'est vraiment pas le produit que je recommanderais"*). L'abstention permet de mitiger les cas indécis, et le jeu d'or documente précisément les angles morts de cette architecture.

## 5. Outils statiques

- **Remarques au départ** :
  - `ruff check .` : **18** remarques (imports non triés `I001`, variables ambiguës `E741`, imports inutilisés `F401`, exceptions non chaînées `B904`, `zip` sans `strict` `B905`).
  - `mypy api` : **1** remarque (`Argument "label" to "PredictResponse" has incompatible type "str"; expected "Literal['POSITIVE', 'NEGATIVE', 'INDETERMINE']"`).
- **Parmi les défauts de la partie 2, combien ruff et mypy avaient-ils signalés ? Qu'en concluez-vous ?** :
  - Seul le défaut de conformité de type de l'étiquette a été détecté par `mypy`. Aucun des autres défauts (texte d'espaces renvoyant un format d'erreur non standard, hallucination sur mots inconnus, gestion inadéquate de `ValueError`, classes inattendues au runtime) n'a été signalé par les outils statiques.
  - **Conclusion** : Ruff et mypy sont indispensables pour garantir l'hygiène du code, la cohérence des conventions et la solidité des contrats d'interfaces statiques. Cependant, ils ne remplacent en rien les tests dynamiques, les tests aux limites et les tests de propriétés qui sont les seuls capables de valider le comportement effectif d'une application face à des entrées imprévues ou des défaillances opérationnelles.
