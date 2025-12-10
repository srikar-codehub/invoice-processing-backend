import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.config import settings
from src.api.router import api_router


# Initialize FastAPI app
app = FastAPI(
    title=settings.APP_TITLE,
    version=settings.APP_VERSION,
    description=settings.APP_DESCRIPTION,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(api_router)


@app.on_event("startup")
async def startup_event():
    """
    Startup event handler
    - Validate configuration
    - Create temp directories
    """
    try:
        settings.validate()
        print("Configuration validated successfully")
        print(f"Project ID: {settings.PROJECT_ID}")
        print(f"BigQuery: {settings.BQ_DATASET}.{settings.BQ_TABLE}")
    except Exception as e:
        print(f"Configuration error: {e}")
        raise

    # Create temp upload directory
    os.makedirs(settings.TEMP_UPLOAD_DIR, exist_ok=True)
    print(f"Temp upload directory: {settings.TEMP_UPLOAD_DIR}")


@app.on_event("shutdown")
async def shutdown_event():
    """
    Shutdown event handler
    """
    print("Shutting down Invoice Processing API")


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8080))
    uvicorn.run(app, host="0.0.0.0", port=port)
