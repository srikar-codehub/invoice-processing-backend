from google.cloud import bigquery
from typing import Dict, Any
from datetime import datetime, timezone
import json

def insert_invoice_row(
    project_id: str,
    dataset: str,
    table: str,
    normalized_invoice: Dict[str, Any],
    docai_entities: list
):
    client = bigquery.Client(project=project_id)
    table_id = f"{project_id}.{dataset}.{table}"

    row = {
        **normalized_invoice,
        "docai_entities": json.dumps(
            docai_entities, ensure_ascii=False
        ),
        "raw_invoice_gcs_uri": None,
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    errors = client.insert_rows_json(
        table_id,
        [row],
        ignore_unknown_values=False
    )

    if errors:
        raise RuntimeError(f"BigQuery insert failed: {errors}")
