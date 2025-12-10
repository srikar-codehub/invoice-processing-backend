from typing import Any, Dict, Optional
from pydantic import BaseModel


class InvoiceProcessResponse(BaseModel):
    """Response from invoice processing endpoint"""
    status: str
    normalized_invoice: Dict[str, Any]
    bigquery_inserted: bool
    invoice_id: Optional[str] = None
