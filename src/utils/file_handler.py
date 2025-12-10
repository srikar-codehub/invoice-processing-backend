import os
import shutil
import uuid
from pathlib import Path
from typing import BinaryIO
from fastapi import UploadFile
from src.config import settings
from src.utils.exceptions import FileValidationError


class FileHandler:
    """Handles file uploads and temporary file management"""

    def __init__(self):
        self.temp_dir = Path(settings.TEMP_UPLOAD_DIR)
        self.temp_dir.mkdir(parents=True, exist_ok=True)

    def validate_file(self, file: UploadFile) -> None:
        """
        Validate uploaded file

        Args:
            file: Uploaded file from FastAPI

        Raises:
            FileValidationError: If file is invalid
        """
        if not file.filename:
            raise FileValidationError("No filename provided")

        file_ext = Path(file.filename).suffix.lower()
        if file_ext not in settings.ALLOWED_EXTENSIONS:
            raise FileValidationError(
                f"File type {file_ext} not allowed. Allowed types: {', '.join(settings.ALLOWED_EXTENSIONS)}"
            )

    async def save_upload_file(self, upload_file: UploadFile) -> Path:
        """
        Save uploaded file to temporary location

        Args:
            upload_file: Uploaded file from FastAPI

        Returns:
            Path to saved file

        Raises:
            FileValidationError: If file is invalid
        """
        self.validate_file(upload_file)

        # Generate unique filename
        file_ext = Path(upload_file.filename).suffix
        unique_filename = f"{uuid.uuid4()}{file_ext}"
        file_path = self.temp_dir / unique_filename

        # Save file
        try:
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(upload_file.file, buffer)
        except Exception as e:
            raise FileValidationError(f"Failed to save file: {str(e)}")
        finally:
            upload_file.file.close()

        return file_path

    def cleanup_file(self, file_path: Path) -> None:
        """
        Delete temporary file

        Args:
            file_path: Path to file to delete
        """
        try:
            if file_path.exists():
                file_path.unlink()
        except Exception:
            pass  # Silently ignore cleanup errors

    def cleanup_old_files(self, max_age_hours: int = 24) -> None:
        """
        Clean up old temporary files

        Args:
            max_age_hours: Maximum age of files to keep in hours
        """
        import time
        current_time = time.time()
        max_age_seconds = max_age_hours * 3600

        for file_path in self.temp_dir.iterdir():
            if file_path.is_file():
                file_age = current_time - file_path.stat().st_mtime
                if file_age > max_age_seconds:
                    self.cleanup_file(file_path)


file_handler = FileHandler()
