from pathlib import Path
from typing import Dict, Any
from src.core.document_ai.processor import process_invoice as process_document_ai
from src.utils.exceptions import DocumentProcessingError


class DocumentService:
    """Service for document processing using Document AI"""

    async def extract_document(self, file_path: Path) -> Dict[str, Any]:
        """
        Extract data from document using Document AI

        Args:
            file_path: Path to the document file

        Returns:
            Dictionary containing document data with entities, text, and full document

        Raises:
            DocumentProcessingError: If processing fails
        """
        try:
            # Call Document AI processor
            document_dict = process_document_ai(file_path)

            # Extract relevant information
            entities = document_dict.get("entities", [])
            text = document_dict.get("text", "")

            return {
                "status": "success",
                "entities": entities,
                "text": text,
                "document": document_dict
            }

        except Exception as e:
            raise DocumentProcessingError(str(e))


document_service = DocumentService()
