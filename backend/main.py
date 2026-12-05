from contextlib import asynccontextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
import json

from fastapi import (
    FastAPI,
    UploadFile,
    File,
    Form,
    Depends,
    HTTPException,
)

from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func

from backend.database import Base, engine, get_db
from backend.models import Document

from backend.services.document_processor import (
    process_document,
)

from backend.services.classifier import (
    AVAILABLE_MODELS,
)


@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Papertrail API",
    version="1.0.0",
    description="AI-powered document intelligence",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/api/documents", status_code=201)
def upload_document(
    file: UploadFile = File(...),
    model: str = Form("scikit-learn"),
    db: Session = Depends(get_db),
):

    if model not in AVAILABLE_MODELS:
        raise HTTPException(
            400, "Invalid model"
        )

    filename = Path(
        file.filename or "document"
    ).name

    extension = Path(filename).suffix.lower()

    allowed = {
        ".pdf", ".png", ".jpg",
        ".jpeg", ".tiff", ".txt",
    }

    if extension not in allowed:
        raise HTTPException(
            400, "Unsupported file type"
        )

    max_size = 5 * 1024 * 1024

    content = file.file.read(max_size + 1)

    if len(content) > max_size:
        raise HTTPException(
            413, "Maximum file size is 5 MB"
        )

    if not content:
        raise HTTPException(
            400, "Empty file"
        )

    with TemporaryDirectory() as directory:

        path = Path(directory) / f"upload{extension}"
        path.write_bytes(content)

        try:
            result = process_document(path, model)
        except ValueError as error:
            raise HTTPException(
                422, str(error)
            ) from error
        except Exception as error:
            raise HTTPException(
                422, "Document processing failed"
            ) from error

    result["filename"] = filename[:255]

    document = Document(**result)

    db.add(document)
    db.commit()
    db.refresh(document)

    return document


@app.get("/api/documents")
def list_documents(
    db: Session = Depends(get_db),
):

    return (
        db.query(Document)
        .order_by(Document.created_at.desc())
        .limit(100)
        .all()
    )


@app.get("/api/documents/{document_id}")
def get_document(
    document_id: int,
    db: Session = Depends(get_db),
):

    document = db.get(Document, document_id)

    if document is None:
        raise HTTPException(
            404, "Document not found"
        )

    return document


@app.delete("/api/documents/{document_id}")
def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
):

    document = db.get(Document, document_id)

    if document is None:
        raise HTTPException(
            404, "Document not found"
        )

    db.delete(document)
    db.commit()

    return {"message": "Document deleted"}


@app.get("/api/models")
def get_models():

    files = {
        "scikit-learn": "sklearn_metrics.json",
        "optimized": "optimized_metrics.json",
        "pytorch": "pytorch_metrics.json",
        "transformer": "transformer_metrics.json",
    }

    results = []

    for name, filename in files.items():

        path = Path("models") / filename

        if path.exists():

            with path.open() as file:
                metrics = json.load(file)

            results.append({
                "id": name,
                **metrics,
            })

    return results


@app.get("/api/stats")
def get_statistics(
    db: Session = Depends(get_db),
):

    total = db.query(Document).count()

    average_confidence = (
        db.query(func.avg(Document.confidence))
        .scalar()
    )

    categories = (
        db.query(
            Document.category,
            func.count(Document.id),
        )
        .group_by(Document.category)
        .all()
    )

    return {
        "total_documents": total,
        "average_confidence": float(
            average_confidence or 0
        ),
        "available_models": len(AVAILABLE_MODELS),
        "categories": {
            category: count
            for category, count in categories
        },
    }
