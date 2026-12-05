from tempfile import TemporaryDirectory
import pymupdf
from PIL import Image
import json
import os

from pathlib import Path
from datetime import datetime, timezone
from threading import BoundedSemaphore, Lock
from collections import deque
from time import monotonic

from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from starlette.responses import JSONResponse

from backend.services.document_processor import process_document

app = FastAPI(
    title="Papertrail Public Demo",
    version="1.0.0"
)

@app.middleware("http")
async def limit_upload_size(request, call_next):
    if request.method == "POST" and request.url.path == "/api/documents":
        length = request.headers.get("content-length")

        if length is None:
            return JSONResponse(
                status_code=411,
                content={"detail": "Content-Length required"}
            )

        try:
            size = int(length)
        except ValueError:
            return JSONResponse(
                status_code=400,
                content={"detail": "Invalid Content-Length"}
            )

        if size < 0 or size > 6 * 1024 * 1024:
            return JSONResponse(
                status_code=413,
                content={"detail": "Request too large"}
            )

    return await call_next(request)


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


@app.post("/api/documents", status_code=201)
def upload_document(
    file: UploadFile = File(...),
    model: str = Form("scikit-learn")
):
    if model not in MODELS:
        raise HTTPException(400, "Model unavailable in public demo")

    filename = Path(file.filename or "document").name
    extension = Path(filename).suffix.lower()

    if extension not in {".pdf", ".png", ".jpg", ".jpeg", ".txt"}:
        raise HTTPException(400, "Unsupported file format")

    if not processing_slot.acquire(blocking=False):
        raise HTTPException(429, "Demo busy. Please try again.")

    try:
        check_quota()

        content = file.file.read(5 * 1024 * 1024 + 1)

        if len(content) > 5 * 1024 * 1024:
            raise HTTPException(413, "Maximum file size is 5 MB")

        if not content:
            raise HTTPException(400, "Empty file")

        with TemporaryDirectory() as directory:
            path = Path(directory) / f"document{extension}"
            path.write_bytes(content)

            if extension == ".pdf":
                with pymupdf.open(path) as pdf:
                    if pdf.needs_pass:
                        raise HTTPException(400, "Encrypted PDF unsupported")

                    if len(pdf) > 5:
                        raise HTTPException(400, "Maximum 5 PDF pages")

                    for page in pdf:
                        if page.rect.width > 1200 or page.rect.height > 1200:
                            raise HTTPException(400, "PDF page too large")

            elif extension in {".png", ".jpg", ".jpeg"}:
                with Image.open(path) as image:
                    if image.width * image.height > 5000000:
                        raise HTTPException(400, "Image resolution too large")

            result = process_document(path, model)

        return {
            **result,
            "filename": filename[:255],
            "id": 0,
            "created_at": datetime.now(timezone.utc).isoformat()
        }

    except HTTPException:
        raise

    except Exception as exc:
        print(f"[UPLOAD] Processing failed: {type(exc).__name__}", flush=True)
        raise HTTPException(422, "Unable to process document")

    finally:
        file.file.close()
        processing_slot.release()
