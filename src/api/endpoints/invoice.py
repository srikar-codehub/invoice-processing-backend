from fastapi import APIRouter, UploadFile, File
from typing import List
from src.schemas.invoice import InvoiceProcessResponse, BatchInvoiceProcessResponse, InvoiceResult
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


@router.post("/invoices/process-batch", response_model=BatchInvoiceProcessResponse, tags=["Invoices"])
async def process_invoice_batch(
    files: List[UploadFile] = File(..., description="Multiple invoice PDF or image files")
):
    """
    Process multiple invoices through full pipeline: extract, normalize, and store.

    This endpoint:
    1. Accepts multiple invoice files
    2. Processes each file sequentially through the full pipeline
    3. Returns individual results for each invoice

    If one invoice fails, processing continues for remaining invoices.
    """
    results = []
    successful_count = 0
    failed_count = 0

    for file in files:
        file_path = None
        try:
            # Save uploaded file
            file_path = await file_handler.save_upload_file(file)

            # Process through full pipeline
            result = await invoice_service.process_invoice_full(file_path)

            # Add successful result
            results.append(InvoiceResult(
                filename=file.filename,
                status="success",
                normalized_invoice=result["normalized_invoice"],
                bigquery_inserted=result["bigquery_inserted"],
                invoice_id=result.get("invoice_id")
            ))
            successful_count += 1

        except Exception as e:
            # Add error result
            results.append(InvoiceResult(
                filename=file.filename,
                status="error",
                error_message=str(e)
            ))
            failed_count += 1

        finally:
            # Cleanup temporary file
            if file_path:
                file_handler.cleanup_file(file_path)

    return BatchInvoiceProcessResponse(
        results=results,
        total_processed=len(files),
        successful=successful_count,
        failed=failed_count
    )
