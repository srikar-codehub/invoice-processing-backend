import os
import json
from pathlib import Path
from typing import Dict, Any

import google.auth
from google.cloud import documentai

from src.core.document_ai.utils import file_to_base64, get_mime_type


def _load_config() -> Dict[str, str]:
    required_vars = [
        "PROJECT_ID",
        "DOCAI_LOCATION",
        "DOCAI_PROCESSOR_ID",
    ]

    config = {}
    for var in required_vars:
        value = os.getenv(var)
        if not value:
            raise EnvironmentError(f"Missing required env var: {var}")
        config[var] = value

    # SERVICE_ACCOUNT_CREDENTIALS is optional (for local dev only)
    config["SERVICE_ACCOUNT_CREDENTIALS"] = os.getenv("SERVICE_ACCOUNT_CREDENTIALS")

    return config


def process_invoice(file_path: Path) -> Dict[str, Any]:
    """
    Sends an invoice file to Google Document AI and returns the parsed document
    as a Python dict.
    """
    config = _load_config()

    base64_content = file_to_base64(file_path)
    mime_type = get_mime_type(file_path)

    # Use service account file if provided (local dev), otherwise use default credentials (Cloud Run)
    if config.get("SERVICE_ACCOUNT_CREDENTIALS"):
        credentials, _ = google.auth.load_credentials_from_file(
            config["SERVICE_ACCOUNT_CREDENTIALS"]
        )
        client = documentai.DocumentProcessorServiceClient(
            credentials=credentials
        )
    else:
        # Use default credentials (Cloud Run service account)
        client = documentai.DocumentProcessorServiceClient()

    processor_name = client.processor_path(
        config["PROJECT_ID"],
        config["DOCAI_LOCATION"],
        config["DOCAI_PROCESSOR_ID"],
    )

    raw_document = documentai.RawDocument(
        content=base64_content,
        mime_type=mime_type,
    )

    request = documentai.ProcessRequest(
        name=processor_name,
        raw_document=raw_document,
    )

    result = client.process_document(request=request)
    document_dict = json.loads(
        documentai.Document.to_json(result.document)
    )

    return document_dict
