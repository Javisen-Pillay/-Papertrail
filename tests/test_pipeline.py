from backend.services.document_processor import process_document


def test_invoice_pipeline():
    result = process_document(
        "samples/invoice.pdf",
        "scikit-learn"
    )

    assert result["filename"] == "invoice.pdf"
    assert result["category"] == "invoice"
    assert result["word_count"] > 0
    assert len(result["extracted_text"]) > 0
    assert result["processing_time_seconds"] >= 0
    assert 0 <= result["confidence"] <= 1


def test_receipt_pipeline():
    result = process_document(
        "samples/receipt.png",
        "scikit-learn"
    )

    assert result["category"] == "receipt"
    assert result["word_count"] > 0


def test_contract_pipeline():
    result = process_document(
        "samples/contract.txt",
        "scikit-learn"
    )

    assert result["category"] == "contract"
    assert result["word_count"] > 0
