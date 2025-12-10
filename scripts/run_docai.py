import argparse
import json
from pathlib import Path

from dotenv import load_dotenv
from document_ai import process_invoice

load_dotenv()


def main():
    parser = argparse.ArgumentParser(
        description="Run Document AI on a local invoice file"
    )
    parser.add_argument(
        "--invoice",
        required=True,
        help="Path to invoice PDF or image"
    )

    args = parser.parse_args()
    invoice_path = Path(args.invoice)

    if not invoice_path.exists():
        raise FileNotFoundError(f"Invoice not found: {invoice_path}")

    print(f"Processing invoice: {invoice_path}")

    document = process_invoice(invoice_path)

    output_dir = Path("data/outputs")
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / f"{invoice_path.stem}_docai.json"

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(document, f, indent=2)

    print(f"✅ DocAI output saved to: {output_file}")


if __name__ == "__main__":
    main()
