"""
Automated FastAPI unit tests for CI/CD verification.
"""
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "Pune Metro AI Backend"


def test_logs_endpoint():
    response = client.get("/logs?limit=5")
    assert response.status_code == 200
    assert isinstance(response.json(), list)