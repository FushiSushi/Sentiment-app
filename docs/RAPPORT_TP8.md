# Rapport du TP 8 — Pipeline Kubeflow

Travail individuel (monôme).

## T1 — Exécution au seuil 0,80

L’image Docker `tp8-kfp` a été construite avec succès. La préparation produit 217 avis d’entraînement et 73 avis de test.

```text
ngram_max = 1 : F1 macro = 0.8445
ngram_max = 2 : F1 macro = 0.8368
ngram_max = 3 : F1 macro = 0.7693
Meilleur F1 : 0.8445
Modèle promu (F1 = 0.8445)
```

Le modèle unigramme est retenu. La durée interne mesurée est de 23,5 s.

## T2 — Graphe initial

```mermaid
flowchart TD
    P[preparer] --> E1[entrainer 1]
    P --> E2[entrainer 2]
    P --> E3[entrainer 3]
    E1 --> C[choisir]
    E2 --> C
    E3 --> C
    C --> S{F1 supérieur ou égal au seuil}
    S -->|Oui| M[promouvoir]
```

La compilation produit quatre déclarations d’image et une condition. Les dépendances apparaissent dans `dependentTasks`. La boucle parcourt les trois valeurs et collecte les scores et les modèles.

## T3 — Seuil 0,85 avant correction

Le meilleur F1 reste 0,8445. La promotion est ignorée et le pipeline se termine avec le statut SUCCESS en 18,2 s. Ce statut confirme l’exécution des étapes prévues. En production, l’absence de signal de refus peut masquer le fait que le champion n’a pas changé. Une notification explicite permet de surveiller ce cas.

## T4 — Cache

| Lancement | Durée interne | Étapes exécutées |
|---|---|---|
| Premier | 16,5 s | Préparation, trois entraînements, choix, promotion |
| Deuxième | 0,4 s | Aucune, résultats réutilisés |
| Ajout de 4 | 6,2 s | Entraînement 4, choix, promotion |

Le quatrième essai obtient 0,7564. Le meilleur modèle reste celui de l’essai 1. Les durées incluent Docker à hauteur de 19,89 s, 3,47 s et 9,20 s respectivement.

## T5 — Signalement du refus

```python
@dsl.component(base_image=IMAGE)
def signaler_refus(f1: float, seuil: float):
    print(f"Refus : F1 = {f1:.4f}, sous le seuil {seuil:.2f}")
```

La branche `dsl.Else()` appelle ce composant lorsque le seuil n’est pas atteint.

```text
Seuil 0,85 : Refus : F1 = 0.8445, sous le seuil 0.85
Seuil 0,80 : Modèle promu (F1 = 0.8445)
```

Les deux branches ont été vérifiées séparément. La compilation finale contient cinq déclarations d’image et deux conditions.

## Discussion

Les cinq thèmes ci-dessous sont déduits de la démarche fournie. Le lien vers les questions originales était inaccessible lors de la rédaction.

1. **Pourquoi une étape de préparation ?** Elle nettoie les données et fournit le même découpage stratifié à tous les entraînements, ce qui rend les scores comparables.
2. **Pourquoi une boucle parallèle ?** Elle décrit les essais indépendants avec un seul composant. Le moteur peut les planifier en parallèle sur un cluster. Le moteur local les a exécutés successivement.
3. **Que signifie SUCCESS lors d’un refus ?** Les tâches prévues ont terminé correctement. Le modèle champion reste inchangé. Le composant de refus rend cette décision visible.
4. **Quand le cache est-il utile ?** Il réutilise les sorties d’étapes dont les entrées sont inchangées. L’ajout d’un essai conserve les résultats des trois entraînements précédents.
5. **Pourquoi un seuil de promotion ?** Il empêche le remplacement du champion par un candidat sous le niveau attendu. Le seuil doit être choisi avec une évaluation représentative et suivi en production.

Les sorties brutes et durées sont dans [TP8_mesures.txt](TP8_mesures.txt). La mesure se reproduit avec `python scripts/mesurer_tp8.py` après construction de l’image. Le dossier de mesures existant doit être renommé avant une nouvelle exécution.
