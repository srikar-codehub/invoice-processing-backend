from fastapi import APIRouter
from src.api.endpoints import health, document, invoice

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(health.router)
api_router.include_router(document.router)
api_router.include_router(invoice.router)
