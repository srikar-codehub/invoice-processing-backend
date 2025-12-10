import json
import os
from typing import Dict, Any, List
from google.cloud import aiplatform
from vertexai.generative_models import GenerativeModel


class GeminiNormalizer:
    """Normalizes invoice entities using Gemini AI"""

    def __init__(self):
        project_id = os.getenv("PROJECT_ID")
        location = os.getenv("LOCATION", "us")

        aiplatform.init(project=project_id, location=location)
        self.model = GenerativeModel("gemini-2.0-flash-lite")

    def normalize_invoice_from_entities(self, entities: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Normalize invoice entities into a standardized schema using Gemini.

        Args:
            entities: List of entities extracted from Document AI

        Returns:
            Dictionary with normalized invoice data
        """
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

        response = self.model.generate_content(
            prompt,
            generation_config={"temperature": 0}
        )

        text = response.text.strip()
        if not text:
            raise RuntimeError("Gemini returned empty response")

        # Extract JSON from response
        start = text.find("{")
        end = text.rfind("}")

        if start == -1 or end == -1:
            raise RuntimeError("No valid JSON found in Gemini response")

        return json.loads(text[start:end + 1])


def normalize_invoice_from_entities(entities: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Convenience function to normalize invoice entities.

    Args:
        entities: List of entities extracted from Document AI

    Returns:
        Dictionary with normalized invoice data
    """
    normalizer = GeminiNormalizer()
    return normalizer.normalize_invoice_from_entities(entities)
