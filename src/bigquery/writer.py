from google.cloud import bigquery
from datetime import datetime
from typing import Dict, Any


def insert_invoice_row(
    project_id: str,
    dataset: str,
    table: str,
    normalized_invoice: Dict[str, Any],
    docai_entities: list
):
    """
    Inserts one normalized invoice row into BigQuery.
    """

    client = bigquery.Client(project=project_id)
    table_id = f"{project_id}.{dataset}.{table}"

    row = {
        **normalized_invoice,
        "docai_entities": docai_entities,
        "raw_invoice_gcs_uri": None,
        "processed_invoice_gcs_uri": None,
        "created_at": datetime.utcnow()
    }

    errors = client.insert_rows_json(
        table_id,
        [row],
        ignore_unknown_values=False
    )

    if errors:
        raise RuntimeError(f"BigQuery insert failed: {errors}")
