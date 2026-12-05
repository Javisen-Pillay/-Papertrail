import pytest

from backend.services.document_extractor import (
    clean_text,
    extract_document
)


def test_clean_text():
    assert clean_text("Hello   world\n\nTest") == "Hello world Test"


def test_extract_txt(tmp_path):
    path = tmp_path / "document.txt"
    path.write_text("This is a sample invoice.")

    result = extract_document(path)

    assert result == "This is a sample invoice."


def test_empty_document(tmp_path):
    path = tmp_path / "empty.txt"
    path.write_text("")

    with pytest.raises(ValueError):
        extract_document(path)


def test_unsupported_format(tmp_path):
    path = tmp_path / "document.csv"
    path.write_text("name,value")

    with pytest.raises(ValueError):
        extract_document(path)


def test_extract_pdf():
    result = extract_document("samples/invoice.pdf")

    assert len(result) > 0
    assert "invoice" in result.lower()


def test_extract_image():
    result = extract_document("samples/receipt.png")

    assert len(result) > 0
    assert "receipt" in result.lower()


def test_extract_scanned_pdf():
    result = extract_document("samples/scanned_receipt.pdf")

    assert len(result) > 0
    assert "receipt" in result.lower()
