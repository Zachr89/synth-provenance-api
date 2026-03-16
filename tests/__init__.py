=== END FILE ===

=== FILE: tests/test_api.py ===
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_root_page():
    response = client.get("/")
    assert response.status_code == 200
    assert "Synth Provenance API" in response.text

def test_generate_without_auth():
    response = client.post("/api/v1/generate", json={
        "provider": "replicate",
        "model": "test-model",
        "input": {"prompt": "test"}
    })
    assert response.status_code == 401

def test_admin_dashboard():
    response = client.get("/admin")
    assert response.status_code == 200
    assert "Admin Dashboard" in response.text
