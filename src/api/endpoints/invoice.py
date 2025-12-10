from fastapi import APIRouter, UploadFile, File
from src.schemas.invoice import InvoiceProcessResponse
from src.services.invoice_service import invoice_service
from src.utils.file_handler import file_handler

router = APIRouter()


@router.post("/invoices/process", response_model=InvoiceProcessResponse, tags=["Invoices"])
async def process_invoice(
    file: UploadFile = File(..., description="Invoice PDF or image file")
):
    """
    Process invoice through full pipeline: extract, normalize, and store.

    This endpoint:
    1. Extracts data using Document AI
    2. Normalizes the data using Gemini AI
    3. Stores the normalized invoice in BigQuery

    Returns the normalized invoice data and confirmation of BigQuery insertion.
    """
    file_path = None
    try:
        # Save uploaded file
        file_path = await file_handler.save_upload_file(file)

        # Process through full pipeline
        result = await invoice_service.process_invoice_full(file_path)

        return InvoiceProcessResponse(**result)

    finally:
        # Cleanup temporary file
        if file_path:
            file_handler.cleanup_file(file_path)
