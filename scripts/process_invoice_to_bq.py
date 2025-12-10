import argparse
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from google.cloud import aiplatform
from vertexai.generative_models import GenerativeModel

from src.document_ai import process_invoice
from src.bigquery import insert_invoice_row


# -------------------------------------------------
# Env + Model init
# -------------------------------------------------

load_dotenv()

PROJECT_ID = os.environ["PROJECT_ID"]
BQ_DATASET = os.environ["BQ_DATASET"]
BQ_TABLE = os.environ["BQ_TABLE"]
LOCATION = os.environ["LOCATION"]

aiplatform.init(project=PROJECT_ID, location=LOCATION)

# ✅ Keep model exactly as requested
model = GenerativeModel("gemini-2.0-flash-lite")


# -------------------------------------------------
# Agent normalization (UNCHANGED prompt)
# -------------------------------------------------

def normalize_invoice_from_entities(entities: list) -> dict:
    prompt = f"""
You are a deterministic JSON mapping engine.

INPUT:
- Google Document AI entities

OUTPUT:
- JSON matching schema exactly

RULES:
- No guessing
- No inference
- Missing data → null
- VALID JSON ONLY

MAPPINGS:
- invoice_id ← invoice_id.mentionText
- invoice_number ← invoice_id.mentionText
- vendor_name ← receiver_name.mentionText
- invoice_date ← invoice_date.normalizedValue.dateValue
- currency ← currency.normalizedValue.text
- subtotal ← net_amount.normalizedValue.floatValue
- total ← total_amount.normalizedValue.floatValue
- tax ← ONLY tax_amount
- All others null

OUTPUT FIELDS:
invoice_id
created_at
vendor_name
invoice_number
invoice_date
due_date
currency
subtotal
tax
total
invoice_summary
overall_confidence
confidence_notes
raw_invoice_gcs_uri

INPUT:
{json.dumps(entities, ensure_ascii=False)}
"""

    response = model.generate_content(
        prompt,
        generation_config={"temperature": 0}
    )

    text = response.text.strip()
    if not text:
        raise RuntimeError("Gemini returned empty response")

    start = text.find("{")
    end = text.rfind("}")

    return json.loads(text[start:end + 1])


# -------------------------------------------------
# Main
# -------------------------------------------------

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--invoice", required=True)
    args = parser.parse_args()

    invoice_path = Path(args.invoice)
    if not invoice_path.exists():
        raise FileNotFoundError(invoice_path)

    print("📄 Running Document AI...")
    document = process_invoice(invoice_path)

    entities = document.get("entities")
    if not entities:
        raise RuntimeError("No entities returned by DocAI")

    print("🧠 Normalizing with Gemini...")
    normalized = normalize_invoice_from_entities(entities)

    print("💾 Writing to BigQuery...")
    insert_invoice_row(
        project_id=PROJECT_ID,
        dataset=BQ_DATASET,
        table=BQ_TABLE,
        normalized_invoice=normalized,
        docai_entities=entities
    )

    print("✅ Invoice processed and stored successfully")


if __name__ == "__main__":
    main()
