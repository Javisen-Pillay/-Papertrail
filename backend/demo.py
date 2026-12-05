import json
import os

from pathlib import Path
from datetime import datetime, timezone
from threading import BoundedSemaphore, Lock
from collections import deque
from time import monotonic

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from backend.services.document_processor import process_document

app = FastAPI(
    title="Papertrail Public Demo",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:4200",
        os.getenv("FRONTEND_URL", "http://localhost:4200")
    ],
    allow_methods=["GET", "POST"],
    allow_headers=["*"]
)

MODELS = ["scikit-learn", "optimized"]

SAMPLES = {
    "invoice.pdf",
    "receipt.png",
    "scanned_receipt.pdf",
    "contract.txt"
}

processing_slot = BoundedSemaphore(1)

request_times = deque()
quota_lock = Lock()
HOURLY_LIMIT = 100


def check_quota():
    now = monotonic()

    with quota_lock:
        while request_times and now - request_times[0] >= 3600:
            request_times.popleft()

        if len(request_times) >= HOURLY_LIMIT:
            raise HTTPException(
                429, "Hourly demo limit reached. Please try again later."
            )

        request_times.append(now)


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/api/config")
def config():
    return {
        "demo_mode": True,
        "available_models": MODELS,
        "samples": sorted(SAMPLES)
    }


@app.post("/api/demo/classify")
def classify(sample: str, model: str = "scikit-learn"):
    if sample not in SAMPLES:
        raise HTTPException(400, "Invalid sample")

    if model not in MODELS:
        raise HTTPException(400, "Model unavailable in public demo")

    if not processing_slot.acquire(blocking=False):
        raise HTTPException(429, "Demo busy. Please try again.")

    try:
        check_quota()
        result = process_document(
            Path("samples") / sample,
            model
        )

        return {
            **result,
            "id": 0,
            "created_at": datetime.now(timezone.utc).isoformat()
        }
    finally:
        processing_slot.release()


@app.get("/api/documents")
def documents():
    return []


@app.get("/api/stats")
def stats():
    return {
        "total_documents": 0,
        "average_confidence": 0,
        "available_models": len(MODELS),
        "categories": {}
    }


@app.get("/api/models")
def models():
    files = {
        "scikit-learn": "sklearn_metrics.json",
        "optimized": "optimized_metrics.json",
        "pytorch": "pytorch_metrics.json",
        "transformer": "transformer_metrics.json"
    }

    results = []

    for name, filename in files.items():
        path = Path("models") / filename

        if path.exists():
            with path.open() as file:
                results.append({
                    "id": name,
                    **json.load(file)
                })

    return results
