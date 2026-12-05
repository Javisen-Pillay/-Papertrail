from backend.services.document_extractor import (
    extract_document,
)

files = [
    "samples/invoice.pdf",
    "samples/receipt.png",
    "samples/scanned_receipt.pdf",
    "samples/contract.txt",
]

for file in files:

    print("\n" + "=" * 50)
    print("File:", file)

    text = extract_document(file)

    print("Extracted text:")
    print(text)

    print("Characters:", len(text))
