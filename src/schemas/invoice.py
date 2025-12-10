from typing import Any, Dict, Optional, List
from pydantic import BaseModel


class InvoiceProcessResponse(BaseModel):
    """Response from invoice processing endpoint"""
    status: str
    normalized_invoice: Dict[str, Any]
    bigquery_inserted: bool
    invoice_id: Optional[str] = None


class InvoiceResult(BaseModel):
    """Result of processing a single invoice in a batch"""
    filename: str
    status: str
    normalized_invoice: Optional[Dict[str, Any]] = None
    bigquery_inserted: Optional[bool] = None
    invoice_id: Optional[str] = None
    error_message: Optional[str] = None


class BatchInvoiceProcessResponse(BaseModel):
    """Response from batch invoice processing endpoint"""
    results: List[InvoiceResult]
    total_processed: int
    successful: int
    failed: int
