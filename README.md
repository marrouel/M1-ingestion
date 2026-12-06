# TP1 – Staging et ingestion

**Nom :** Marouane Elabidi

## API choisie
- **URL :** https://api.github.com/repos/apache/airflow/issues?per_page=50
- **Où est la liste :** à la racine de la réponse (le JSON est directement un tableau)
- **Champ identifiant :** `id`

## Commandes
- Appliquer le squelette : ouvrir `sql/002_init_github.sql` dans la connexion `oracle-free-staging`, puis F5
- Lancer l'ingestion : `python3 ingest_github.py`

## Frontières du schéma (partie 2.3)
| Connexion | Requête | Résultat obtenu |
|---|---|---|
| oracle-free-staging | `SELECT count(*) FROM github_issues_raw;` | 0 |
| oracle-free-admin | `SELECT count(*) FROM staging.github_issues_raw;` | 0 |
| oracle-free-integration | `SELECT count(*) FROM staging.github_issues_raw;` | ORA-00942: table or view "STAGING"."GITHUB_ISSUES_RAW" does not exist |

## Trois lancements successifs
```
run 99dd1357-e78b-421d-b1d8-caed3060df24 : 50 insérées, 0 doublons
run b5b0d6a6-e176-480a-8aae-a2134cfc63c4 : 0 insérées, 50 doublons
run a78123e2-f10b-49ac-8d31-6e8e44083876 : 0 insérées, 50 doublons
```

Requête :
```sql
SELECT run_id, count(*) AS lignes, min(ingested_at) AS debut
FROM github_issues_raw
GROUP BY run_id
ORDER BY debut;
```
Résultat :

| RUN_ID | LIGNES | DEBUT |
|---|---|---|
| 99dd1357-e78b-421d-b1d8-caed3060df24 | 50 | 2026-12-06 15:56:57.931700 |

Si quelques lignes sont insérées aux lancements 2 ou 3, c'est qu'une issue a changé entre-temps (nouveau commentaire, label, etc.) : son payload change, donc son hash aussi, et le staging la garde comme une nouvelle version.

## Panne (partie 3.2)
Test : URL remplacée par une URL fausse, puis relance.

- **Le script a-t-il planté ?** Oui, avec l'erreur : `requests.exceptions.ConnectionError: HTTPSConnectionPool(host='api.github.invalid', port=443): Max retries exceeded with url: /repos/apache/airflow/issues?per_page=50 (Caused by NameResolutionError("<`. L'erreur vient de `fetch()`, avant toute connexion à la base.
- **Qu'y a-t-il dans la base pour ce run_id ?** Rien : 50 lignes avant le lancement en panne, 50 après. `store()` n'a jamais été appelée.
- **Que ferais-je demain matin ?** Lire l'erreur, vérifier que l'API répond (navigateur, page de statut GitHub), corriger l'URL ou attendre le retour du réseau, puis relancer le script. Les doublons étant attrapés par la contrainte UNIQUE, relancer ne présente aucun risque.
- **Relance après correction :** `run cb89cc99-14f2-49ee-9c7c-e871e7e55f86 : 0 insérées, 50 doublons`
