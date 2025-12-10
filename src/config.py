import os
from typing import Optional
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Application configuration settings"""

    # GCP Project Settings
    PROJECT_ID: str = os.getenv("PROJECT_ID", "")
    LOCATION: str = os.getenv("LOCATION", "us")

    # Document AI Settings
    DOCAI_LOCATION: str = os.getenv("DOCAI_LOCATION", "us")
    DOCAI_PROCESSOR_ID: str = os.getenv("DOCAI_PROCESSOR_ID", "")
    SERVICE_ACCOUNT_CREDENTIALS: Optional[str] = os.getenv("SERVICE_ACCOUNT_CREDENTIALS")

    # BigQuery Settings
    BQ_DATASET: str = os.getenv("BQ_DATASET", "")
    BQ_TABLE: str = os.getenv("BQ_TABLE", "")

    # FastAPI Settings
    APP_TITLE: str = "Invoice Processing API"
    APP_VERSION: str = "1.0.0"
    APP_DESCRIPTION: str = "API for processing invoices using Document AI and Gemini"

    # CORS Settings
    CORS_ORIGINS: list = [
        "http://localhost:3000",
        "http://localhost:8080",
        "http://localhost:5173",
    ]

    # File Upload Settings
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_EXTENSIONS: set = {".pdf", ".png", ".jpg", ".jpeg", ".tiff", ".tif"}
    TEMP_UPLOAD_DIR: str = "data/temp_uploads"

    def validate(self):
        """Validate required settings"""
        required_vars = [
            "PROJECT_ID",
            "DOCAI_PROCESSOR_ID",
            "BQ_DATASET",
            "BQ_TABLE",
        ]
        missing = [var for var in required_vars if not getattr(self, var)]
        if missing:
            raise ValueError(f"Missing required environment variables: {', '.join(missing)}")


settings = Settings()
