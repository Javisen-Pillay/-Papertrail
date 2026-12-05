from pathlib import Path
import re

import pymupdf
import pytesseract
from PIL import Image


def clean_text(text):
    return re.sub(r"\s+", " ", text).strip()


def extract_pdf(file_path):

    pages = []

    with pymupdf.open(file_path) as document:

        for page in document:

            text = page.get_text()

            if not text.strip():

                pixmap = page.get_pixmap(dpi=200)

                image = Image.frombytes(
                    "RGB",
                    (pixmap.width, pixmap.height),
                    pixmap.samples,
                )

                text = pytesseract.image_to_string(
                    image, timeout=45
                )

            pages.append(text)

    return clean_text(" ".join(pages))


def extract_image(file_path):

    with Image.open(file_path) as image:

        text = pytesseract.image_to_string(
            image.convert("RGB"), timeout=45
        )

    return clean_text(text)


def extract_document(file_path):

    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(
            f"File not found: {file_path}"
        )

    extension = path.suffix.lower()

    if extension == ".pdf":
        text = extract_pdf(path)

    elif extension in [
        ".png", ".jpg", ".jpeg", ".tiff"
    ]:
        text = extract_image(path)

    elif extension == ".txt":
        text = path.read_text(encoding="utf-8")
        text = clean_text(text)

    else:
        raise ValueError(
            f"Unsupported file type: {extension}"
        )

    if not text:
        raise ValueError(
            "No readable text found in document"
        )

    return text
