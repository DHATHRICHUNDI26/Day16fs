
import os
import pytest
from playwright.sync_api import sync_playwright


BASE_URL = "http://127.0.0.1:8000"
TOKEN = "test-secret"


@pytest.fixture
def api():
    with sync_playwright() as playwright:
        request = playwright.request.new_context(
            base_url=BASE_URL,
            extra_http_headers={
                "Authorization": f"Bearer {TOKEN}"
            }
        )
        yield request
        request.dispose()


def test_create_and_retrieve_task(api):
    # Create a task
    response = api.post(
        "/tasks",
        data={
            "title": "Playwright QA Task",
            "description": "Testing task creation and retrieval"
        }
    )

    assert response.status == 200
    task = response.json()

    assert task["title"] == "Playwright QA Task"
    assert task["description"] == "Testing task creation and retrieval"
    assert task["completed"] is False

    # Retrieve the created task
    task_id = task["id"]
    get_response = api.get(f"/tasks/{task_id}")

    assert get_response.status == 200
    assert get_response.json()["id"] == task_id


def test_authentication_rejects_invalid_requests():
    with sync_playwright() as playwright:
        request = playwright.request.new_context(
            base_url=BASE_URL
        )

        # Missing token
        missing_response = request.get("/tasks")
        assert missing_response.status == 401

        # Invalid token
        invalid_request = playwright.request.new_context(
            base_url=BASE_URL,
            extra_http_headers={
                "Authorization": "Bearer wrong-token"
            }
        )

        invalid_response = invalid_request.get("/tasks")
        assert invalid_response.status == 403

        invalid_request.dispose()
        request.dispose()


def test_update_and_delete_task(api):
    # Create a task for testing
    create_response = api.post(
        "/tasks",
        data={
            "title": "Task Before Update",
            "description": "Testing update and deletion"
        }
    )

    assert create_response.status == 200
    task_id = create_response.json()["id"]

    # Update the task
    update_response = api.put(
        f"/tasks/{task_id}",
        data={
            "title": "Task After Update",
            "completed": True
        }
    )

    assert update_response.status == 200
    updated_task = update_response.json()

    assert updated_task["title"] == "Task After Update"
    assert updated_task["completed"] is True

    # Delete the task
    delete_response = api.delete(f"/tasks/{task_id}")

    assert delete_response.status == 200

    # Verify deletion
    get_response = api.get(f"/tasks/{task_id}")
    assert get_response.status == 404
