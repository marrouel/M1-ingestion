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
| oracle-free-staging | `SELECT count(*) FROM github_issues_raw;` | {{STAGING}} |
| oracle-free-admin | `SELECT count(*) FROM staging.github_issues_raw;` | {{ADMIN}} |
| oracle-free-integration | `SELECT count(*) FROM staging.github_issues_raw;` | {{INTEGRATION}} |

## Trois lancements successifs
```
{{RUNS}}
```

Requête :
```sql
SELECT run_id, count(*) AS lignes, min(ingested_at) AS debut
FROM github_issues_raw
GROUP BY run_id
ORDER BY debut;
```
Résultat :

{{GROUPBY}}

Si quelques lignes sont insérées aux lancements 2 ou 3, c'est qu'une issue a changé entre-temps (nouveau commentaire, label, etc.) : son payload change, donc son hash aussi, et le staging la garde comme une nouvelle version.

## Panne (partie 3.2)
Test : URL remplacée par une URL fausse, puis relance.

- **Le script a-t-il planté ?** Oui, avec l'erreur : `{{PANNE_ERR}}`. L'erreur vient de `fetch()`, avant toute connexion à la base.
- **Qu'y a-t-il dans la base pour ce run_id ?** Rien : {{PANNE_AVANT}} lignes avant le lancement en panne, {{PANNE_APRES}} après. `store()` n'a jamais été appelée.
- **Que ferais-je demain matin ?** Lire l'erreur, vérifier que l'API répond (navigateur, page de statut GitHub), corriger l'URL ou attendre le retour du réseau, puis relancer le script. Les doublons étant attrapés par la contrainte UNIQUE, relancer ne présente aucun risque.
- **Relance après correction :** `{{RELANCE}}`
