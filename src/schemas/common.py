from typing import Optional, Any, Dict
from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Health check response"""
    status: str


class ErrorResponse(BaseModel):
    """Error response"""
    detail: str


class SuccessResponse(BaseModel):
    """Generic success response"""
    status: str
    message: Optional[str] = None
    data: Optional[Dict[str, Any]] = None
