"""Ingestion des issues GitHub (apache/airflow) dans staging.github_issues_raw."""
import hashlib
import json
import os
import uuid

import oracledb
import requests
from dotenv import load_dotenv

SOURCE = "github"
URL = "https://api.github.com/repos/apache/airflow/issues"
PARAMS = {"per_page": 50}


def fetch() -> list[dict]:
    """Appelle l'API et renvoie la liste d'issues. Ne connait pas la base."""
    response = requests.get(URL, params=PARAMS, timeout=10)
    response.raise_for_status()
    return response.json()  # chez GitHub, la liste est directement a la racine


def store(items: list[dict], run_id: str) -> tuple[int, int]:
    """Insere une ligne par issue. Ne connait pas l'API."""
    load_dotenv()
    inserees, doublons = 0, 0
    endpoint = f"{URL}?per_page={PARAMS['per_page']}"

    with oracledb.connect(
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        dsn=os.environ["DB_DSN"],
    ) as conn:
        cur = conn.cursor()
        for item in items:
            external_id = str(item["id"])
            raw = json.dumps(item, sort_keys=True)
            payload_hash = hashlib.sha256(raw.encode("utf-8")).hexdigest()
            try:
                cur.execute(
                    """INSERT INTO github_issues_raw
                       (source, endpoint, external_id, run_id, payload, payload_hash)
                       VALUES (:1, :2, :3, :4, :5, :6)""",
                    [SOURCE, endpoint, external_id, run_id, raw, payload_hash],
                )
                inserees += 1
            except oracledb.IntegrityError as e:
                (error,) = e.args
                if error.code == 1:  # ORA-00001 : contrainte UNIQUE violee
                    doublons += 1
                else:
                    raise
        conn.commit()  # un seul commit : tout ou rien
    return inserees, doublons


if __name__ == "__main__":
    run_id = str(uuid.uuid4())
    inserees, doublons = store(fetch(), run_id)
    print(f"run {run_id} : {inserees} insérées, {doublons} doublons")
