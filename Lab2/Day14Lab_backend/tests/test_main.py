
from fastapi.testclient import TestClient

from backend.main import app
from backend.schemas import TriageSuggestion

client = TestClient(app)


def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "AI Ticket Triage API is running"
    }


def test_triage_success(monkeypatch):
    suggestion = TriageSuggestion(
        category="Network",
        priority="High",
        suggested_reply="Our team will investigate your VPN issue."
    )

    metrics = {
        "latency_ms": 100,
        "attempts": 1
    }

    def mock_generate_triage(ticket):
        return suggestion, metrics

    monkeypatch.setattr(
        "backend.main.generate_triage",
        mock_generate_triage
    )

    response = client.post(
        "/triage",
        json={
            "subject": "Unable to access VPN",
            "description": "VPN connection is failing."
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "success"
    assert data["triage_mode"] == "ai"
    assert data["suggestion"]["category"] == "Network"
    assert data["suggestion"]["priority"] == "High"
    assert data["metrics"] == metrics


def test_triage_fallback_when_ai_unavailable(monkeypatch):

    def mock_generate_triage(ticket):
        raise RuntimeError("AI service unavailable")

    monkeypatch.setattr(
        "backend.main.generate_triage",
        mock_generate_triage
    )

    response = client.post(
        "/triage",
        json={
            "subject": "Unable to access VPN",
            "description": "VPN connection is failing."
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "fallback"
    assert data["triage_mode"] == "manual"
    assert data["suggestion"] is None
    assert data["error_type"] == "RuntimeError"
    assert "classify the ticket manually" in data["message"]
