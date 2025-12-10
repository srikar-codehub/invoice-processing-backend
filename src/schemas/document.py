from typing import Any, Dict, List, Optional
from pydantic import BaseModel


class DocumentProcessResponse(BaseModel):
    """Response from document processing endpoint"""
    status: str
    entities: List[Dict[str, Any]]
    text: Optional[str] = None
    document: Dict[str, Any]
