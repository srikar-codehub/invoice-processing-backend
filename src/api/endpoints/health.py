from fastapi import APIRouter
from src.schemas.common import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """
    Health check endpoint for Cloud Run and monitoring
    """
    return HealthResponse(status="healthy")
