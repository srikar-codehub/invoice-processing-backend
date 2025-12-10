from fastapi import APIRouter, UploadFile, File
from src.schemas.document import DocumentProcessResponse
from src.services.document_service import document_service
from src.utils.file_handler import file_handler

router = APIRouter()


@router.post("/documents/process", response_model=DocumentProcessResponse, tags=["Documents"])
async def process_document(
    file: UploadFile = File(..., description="Invoice PDF or image file")
):
    """
    Extract data from document using Document AI (raw extraction only).

    This endpoint processes a document and returns the raw Document AI output
    including entities, extracted text, and the full document structure.

    No normalization or BigQuery storage is performed.
    """
    file_path = None
    try:
        # Save uploaded file
        file_path = await file_handler.save_upload_file(file)

        # Process with Document AI
        result = await document_service.extract_document(file_path)

        return DocumentProcessResponse(**result)

    finally:
        # Cleanup temporary file
        if file_path:
            file_handler.cleanup_file(file_path)
