import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.main import app
from backend.database import Base, get_db


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    Base.metadata.create_all(bind=engine)

    TestingSession = sessionmaker(bind=engine)

    def override_get_db():
        db = TestingSession()

        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_empty_documents(client):
    response = client.get("/api/documents")

    assert response.status_code == 200
    assert response.json() == []


def test_empty_stats(client):
    response = client.get("/api/stats")

    assert response.status_code == 200
    assert response.json()["total_documents"] == 0


def test_models(client):
    response = client.get("/api/models")

    assert response.status_code == 200
    assert len(response.json()) == 4


def test_document_not_found(client):
    response = client.get("/api/documents/999")

    assert response.status_code == 404


def test_upload_and_delete(client):
    response = client.post(
        "/api/documents",
        files={
            "file": (
                "invoice.txt",
                b"Invoice 123. Total due $500. Payment required.",
                "text/plain"
            )
        },
        data={"model": "scikit-learn"}
    )

    assert response.status_code == 201

    document = response.json()
    document_id = document["id"]

    assert document["filename"] == "invoice.txt"
    assert document["word_count"] > 0

    response = client.get(f"/api/documents/{document_id}")
    assert response.status_code == 200

    response = client.get("/api/stats")
    assert response.json()["total_documents"] == 1

    response = client.delete(f"/api/documents/{document_id}")
    assert response.status_code == 200

    response = client.get(f"/api/documents/{document_id}")
    assert response.status_code == 404


def test_invalid_model(client):
    response = client.post(
        "/api/documents",
        files={
            "file": ("test.txt", b"Sample text", "text/plain")
        },
        data={"model": "invalid-model"}
    )

    assert response.status_code == 400


def test_invalid_file_format(client):
    response = client.post(
        "/api/documents",
        files={
            "file": ("test.csv", b"sample,data", "text/csv")
        },
        data={"model": "scikit-learn"}
    )

    assert response.status_code == 400


def test_empty_file(client):
    response = client.post(
        "/api/documents",
        files={
            "file": ("empty.txt", b"", "text/plain")
        },
        data={"model": "scikit-learn"}
    )

    assert response.status_code == 400
