import os

os.environ.setdefault("DATABASE_URL", "sqlite+pysqlite:///:memory:")
os.environ.setdefault("JWT_SECRET", "test-secret-that-is-long-enough")

from fastapi.testclient import TestClient

from app.main import app


def test_health_check():
    client = TestClient(app)
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_openapi_is_available():
    client = TestClient(app)
    response = client.get("/api/openapi.json")
    assert response.status_code == 200
    assert "NeuroDrive" in response.json()["info"]["title"]
