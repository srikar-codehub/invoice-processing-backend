from pathlib import Path
from typing import Dict, Any
from src.core.document_ai.processor import process_invoice as process_document_ai
from src.core.gemini.normalizer import normalize_invoice_from_entities
from src.core.bigquery.writer import insert_invoice_row
from src.config import settings
from src.utils.exceptions import InvoiceProcessingError


class InvoiceService:
    """Service for full invoice processing pipeline"""

    async def process_invoice_full(self, file_path: Path) -> Dict[str, Any]:
        """
        Process invoice through full pipeline: extract, normalize, store

        Args:
            file_path: Path to the invoice file

        Returns:
            Dictionary containing normalized invoice and BigQuery status

        Raises:
            InvoiceProcessingError: If processing fails
        """
        try:
            # Step 1: Extract with Document AI
            document_dict = process_document_ai(file_path)
            entities = document_dict.get("entities", [])

            if not entities:
                raise RuntimeError("No entities extracted from invoice")

            # Step 2: Normalize with Gemini
            normalized_invoice = normalize_invoice_from_entities(entities)

            # Step 3: Insert into BigQuery
            insert_invoice_row(
                project_id=settings.PROJECT_ID,
                dataset=settings.BQ_DATASET,
                table=settings.BQ_TABLE,
                normalized_invoice=normalized_invoice,
                docai_entities=entities
            )

            return {
                "status": "success",
                "normalized_invoice": normalized_invoice,
                "bigquery_inserted": True,
                "invoice_id": normalized_invoice.get("invoice_id")
            }

        except Exception as e:
            raise InvoiceProcessingError(str(e))


invoice_service = InvoiceService()
