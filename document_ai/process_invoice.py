import os
import json
import base64
import argparse
from pathlib import Path
from dotenv import load_dotenv
from google.cloud import documentai
import google.auth


load_dotenv()

PROJECT_ID = os.getenv("PROJECT_ID")
LOCATION = os.getenv("DOCAI_LOCATION")
PROCESSOR_ID = os.getenv("DOCAI_PROCESSOR_ID")
SERVICE_ACCOUNT_CREDENTIALS = os.getenv("SERVICE_ACCOUNT_CREDENTIALS")

OUTPUT_DIR = "output"


def validate_env():
    required = [
        PROJECT_ID,
        LOCATION,
        PROCESSOR_ID,
        SERVICE_ACCOUNT_CREDENTIALS
    ]
    if not all(required):
        raise EnvironmentError(
            "Missing required environment variables. "
            "Check your .env file."
        )


def file_to_base64(file_path: Path) -> str:
    with open(file_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def get_mime_type(file_path: Path) -> str:
    ext = file_path.suffix.lower()
    if ext == ".pdf":
        return "application/pdf"
    if ext in [".jpg", ".jpeg"]:
        return "image/jpeg"
    if ext == ".png":
        return "image/png"
    raise ValueError(f"Unsupported file type: {ext}")


def process_invoice(file_path: Path) -> dict:
    if not file_path.exists():
        raise FileNotFoundError(f"Invoice not found: {file_path}")

    base64_content = file_to_base64(file_path)
    mime_type = get_mime_type(file_path)

    credentials, _ = google.auth.load_credentials_from_file(
        SERVICE_ACCOUNT_CREDENTIALS
    )

    client = documentai.DocumentProcessorServiceClient(
        credentials=credentials
    )

    processor_name = client.processor_path(
        PROJECT_ID, LOCATION, PROCESSOR_ID
    )

    raw_document = documentai.RawDocument(
        content=base64_content,
        mime_type=mime_type
    )

    request = documentai.ProcessRequest(
        name=processor_name,
        raw_document=raw_document
    )

    result = client.process_document(request=request)
    return json.loads(documentai.Document.to_json(result.document))


def save_result(document: dict, source_file: Path):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    output_file = Path(OUTPUT_DIR) / f"{source_file.stem}_docai.json"

    with open(output_file, "w") as f:
        json.dump(document, f, indent=2)

    print(f"✅ Document AI result saved to: {output_file}")


def main():
    parser = argparse.ArgumentParser(
        description="Process an invoice using Google Document AI"
    )
    parser.add_argument(
        "--invoice",
        required=True,
        type=str,
        help="Path to invoice file (PDF or image)"
    )

    args = parser.parse_args()

    validate_env()

    invoice_path = Path(args.invoice)

    print(f"📂 Processing invoice: {invoice_path}")

    document = process_invoice(invoice_path)
    save_result(document, invoice_path)

    entities = document.get("entities", [])
    print(f"📊 Extracted {len(entities)} entities")

    for e in entities:
        print(f"- {e.get('type')}: {e.get('mentionText')}")


if __name__ == "__main__":
    main()
    