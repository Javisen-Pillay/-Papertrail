import json

from backend.services.document_processor import (
    process_document,
)

files = [
    "samples/invoice.pdf",
    "samples/receipt.png",
    "samples/scanned_receipt.pdf",
    "samples/contract.txt",
]

for file in files:

    result = process_document(file)

    print("\n" + "=" * 50)

    print(json.dumps(
        result,
        indent=2,
    ))
