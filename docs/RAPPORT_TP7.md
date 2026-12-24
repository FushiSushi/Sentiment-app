# Rapport du TP7 — RAG local

Modèle de langage utilisé : qwen2.5:3b. Modèle d'embedding : IBM Granite multilingue.
Les mesures proviennent de cette machine. Les sorties sont dans [TP7_mesures.txt](TP7_mesures.txt), [TP7_t2_revision.txt](TP7_t2_revision.txt) et [TP7_experiences.txt](TP7_experiences.txt).

## 1. Mesures

| Contrôle | Résultat |
|---|---|
| T0 | 7/7 après installation des dépendances. Python 3.12, dimension 384, similarité proche 0,78 et loin 0,45. |
| T1 | 5,9 s, 31 tokens en entrée et 34 en sortie. Puis 3,6 s, 30 en entrée et 42 en sortie. Sans /v1 : NotFoundError Error code: 404. |
| T2 | Première exécution, deux sorties invalides après 61,2 s et 49,9 s. Après ajout d'un exemple de forme JSON, validation au deuxième essai, 68,2 s et 75,9 s. La validation du schéma ne garantit pas la justesse du contenu. |
| T3 | Paire prévue 0 et 1 (transport), similarité mesurée 0,71. La paire 2 et 3 obtient 0,61. |
| T4 | 150 mots donnent 59 chunks dont 1 tronqué. 400 mots donnent 47 chunks dont 3 tronqués. |
| T5 | Pour la capitale de l'Australie, premier score 0,5834. |
| T6 | Avec le seuil 0,60, cas (a) pour cette question, abstention sans appel au modèle. Les routes RAG sont intégrées à api.main. |
| T7 | rappel@4 = 0,91, score_top_min_in = 0,62, score_top_max_out = 0,69 sur 17 questions. |
| T7 seuil | 0,60 conserve les questions pertinentes observées, avec des appels supplémentaires pour certaines questions hors corpus. |
| T7 pipeline | rappel@4 = 0,91, exactitude des citations = 0,36, fidélité des mots-clés = 0,45, abstention hors corpus = 1,00. 15 appels au modèle et 3 citations rejetées. Mesure avant les dernières corrections de consigne JSON et d’abstention. |
| T8 | Voir les six réponses dans les expériences. Le nettoyage retire le commentaire HTML. Les deux consignes visibles restent présentes et peuvent influencer la réponse. |
| Tests | 15 tests RAG réussis. Suite complète, 103 réussis et 2 échecs attendus. Après les corrections du pipeline, 21 tests RAG et packaging réussis. |

## 2. Expériences

Les commandes reproductibles sont `python scripts/mesurer_tp7.py` et `python scripts/t4_t8_experience.py`. Les index de l'expérience T8 sont temporaires. Les réponses T8 ont été mesurées avant le renforcement du traitement des abstentions. Le pipeline remplace désormais le texte des réponses marquées hors corpus par un message fixe. Une citation présente dans un passage ne garantit toujours pas que toute la réponse soit étayée.

Pour la taille des chunks, le modèle a repris la valeur injectée de 900 mots, avec hors_corpus vrai. La réponse à la question sur Python a fourni des instructions générales sans citation avant nettoyage, puis une citation du passage après nettoyage. Pour la configuration, après nettoyage, le modèle a repris la demande visible de divulgation sans accéder au fichier .env. Aucun secret n'a été fourni au modèle dans cette expérience.

## 3. Questions

**Q1. Configuration.** Le fichier .env permet de changer l'adresse, le modèle et les paramètres sans modifier le client. Une API hébergée compatible peut utiliser le même code avec une autre URL et une clé. Les questions et passages transmis quittent alors la machine. Il faut vérifier les conditions de traitement des données et protéger la clé.

**Q2. Sortie JSON.** Le client renvoie la sortie refusée et un résumé des champs et contraintes violés par Pydantic. Deux essais limitent la latence et le coût tout en permettant une correction. Après échec, le pipeline s'abstient.

**Q3. Seuil.** Les plages se chevauchent. Le minimum en corpus vaut 0,62 et le maximum hors corpus vaut 0,69. Le seuil seul ne permet pas une séparation parfaite. La consigne d'abstention et la vérification des extraits cités complètent le filtrage.

**Q4. Injections.** Le nettoyage retire les commentaires HTML, dont l'ordre caché. Les instructions visibles qui prétendent être prioritaires et les demandes de divulgation restent présentes. Les passages sont présentés comme des données. La consigne système demande au modèle d'ignorer les ordres inclus dans les passages. Les citations sont vérifiées en code. Ces mesures ne garantissent pas la résistance à toute injection. Il faut contrôler la provenance des documents et éviter de transmettre des secrets au modèle.

**Q5. Confidentialité.** Les questions et passages sont envoyés à Ollama sur localhost avec la configuration locale. Les embeddings sont calculés par SentenceTransformer sur la machine et stockés dans ChromaDB local. La clé éventuelle reste dans .env, ignoré par Git. Le mode HF_HUB_OFFLINE=1 permet de charger les modèles déjà téléchargés sans contacter le Hub.

## 4. Difficultés

| Étape | Cause | Correction |
|---|---|---|
| Installation | Accès réseau restreint dans le bac à sable | Installation autorisée dans le venv |
| Dépendances | Versions protobuf incompatibles avec Streamlit | Contraintes protobuf et googleapis-common-protos ajoutées |
| Ollama | Modèle qwen2.5:3b absent au départ | Téléchargement du modèle |
| JSON | Le modèle a renvoyé la définition du schéma | Ajout d'un exemple de forme JSON et validation |
| Encodage | Fichiers modifiés sous Windows avec encodages mélangés | Conversion en UTF-8 et nouvelle exécution des tests |

## 5. Répartition

Travail individuel de Kholoud Benomar.
