from pathlib import Path
import time

from backend.services.document_extractor import (
    extract_document,
)

from backend.services.classifier import (
    classify_text,
)


def process_document(
    file_path,
    model="scikit-learn",
):

    start = time.perf_counter()

    text = extract_document(file_path)

    result = classify_text(text, model)

    return {
        "filename": Path(file_path).name,
        "extracted_text": text,
        "word_count": len(text.split()),
        "category": result["category"],
        "confidence": result["confidence"],
        "probabilities": result["probabilities"],
        "model": result["model"],
        "processing_time_seconds": round(
            time.perf_counter() - start, 4
        ),
    }
