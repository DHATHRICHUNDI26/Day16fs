
import socket
import threading
import time
from contextlib import contextmanager

import pytest
import uvicorn
from playwright.sync_api import sync_playwright

from backend.main import app
from backend.schemas import TriageSuggestion


@contextmanager
def start_test_server():
    # Find an available local port.
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()

    config = uvicorn.Config(
        app,
        host="127.0.0.1",
        port=port,
        log_level="error",
        access_log=False
    )

    server = uvicorn.Server(config)

    thread = threading.Thread(
        target=server.run,
        daemon=True
    )
    thread.start()

    # Wait until the API server is ready.
    deadline = time.monotonic() + 10

    while time.monotonic() < deadline:
        try:
            connection = socket.create_connection(
                ("127.0.0.1", port),
                timeout=0.2
            )
            connection.close()
            break
        except OSError:
            if not thread.is_alive():
                raise RuntimeError("Test API server failed to start")
            time.sleep(0.1)
    else:
        server.should_exit = True
        thread.join(timeout=5)
        raise RuntimeError("Test API server startup timed out")

    try:
        with sync_playwright() as playwright:
            request = playwright.request.new_context(
                base_url=f"http://127.0.0.1:{port}"
            )

            try:
                yield request
            finally:
                request.dispose()
    finally:
        server.should_exit = True
        thread.join(timeout=5)


# FLOW 1: Successful AI ticket triage
def test_e2e_successful_triage(monkeypatch):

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

    with start_test_server() as api:

        response = api.post(
            "/triage",
            data={
                "subject": "Unable to access VPN",
                "description": "VPN connection is failing."
            }
        )

        assert response.status == 200

        data = response.json()

        assert data["status"] == "success"
        assert data["triage_mode"] == "ai"
        assert data["suggestion"]["category"] == "Network"
        assert data["suggestion"]["priority"] == "High"


# FLOW 2: AI unavailable - manual fallback
def test_e2e_ai_unavailable_fallback(monkeypatch):

    def mock_generate_triage(ticket):
        raise RuntimeError("AI service unavailable")

    monkeypatch.setattr(
        "backend.main.generate_triage",
        mock_generate_triage
    )

    with start_test_server() as api:

        response = api.post(
            "/triage",
            data={
                "subject": "Unable to access VPN",
                "description": "VPN connection is failing."
            }
        )

        assert response.status == 200

        data = response.json()

        assert data["status"] == "fallback"
        assert data["triage_mode"] == "manual"
        assert data["suggestion"] is None
        assert data["error_type"] == "RuntimeError"


# FLOW 3: Invalid ticket input
def test_e2e_invalid_ticket_validation(monkeypatch):

    def mock_generate_triage(ticket):
        pytest.fail("AI service should not run for invalid input")

    monkeypatch.setattr(
        "backend.main.generate_triage",
        mock_generate_triage
    )

    with start_test_server() as api:

        response = api.post(
            "/triage",
            data={
                "description": "VPN connection is failing."
            }
        )

        assert response.status == 422
