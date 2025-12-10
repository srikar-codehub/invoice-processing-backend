import base64
from pathlib import Path


SUPPORTED_MIME_TYPES = {
    ".pdf": "application/pdf",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
}


def get_mime_type(file_path: Path) -> str:
    ext = file_path.suffix.lower()
    if ext not in SUPPORTED_MIME_TYPES:
        raise ValueError(f"Unsupported file type: {ext}")
    return SUPPORTED_MIME_TYPES[ext]


def file_to_base64(file_path: Path) -> str:
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    with open(file_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")
