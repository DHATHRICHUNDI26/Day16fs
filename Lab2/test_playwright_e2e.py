
import pytest
from playwright.sync_api import sync_playwright
from uuid import uuid4

BASE_URL = "http://127.0.0.1:8000"
AUTH_HEADERS = {
    "Authorization": "Bearer test-secret"
}


@pytest.fixture
def api():
    with sync_playwright() as playwright:
        request = playwright.request.new_context(
            base_url=BASE_URL,
            extra_http_headers=AUTH_HEADERS
        )
        yield request
        request.dispose()


# E2E FLOW 1: Create and retrieve a task
def test_e2e_create_and_retrieve_task(api):
    title = f"Playwright Task {uuid4().hex[:8]}"

    response = api.post(
        "/tasks",
        data={
            "title": title,
            "description": "E2E creation test"
        }
    )

    assert response.status == 200
    task = response.json()
    task_id = task["id"]

    get_response = api.get(f"/tasks/{task_id}")

    assert get_response.status == 200
    assert get_response.json()["title"] == title

    api.delete(f"/tasks/{task_id}")


# E2E FLOW 2: Update a task
def test_e2e_update_task(api):
    response = api.post(
        "/tasks",
        data={"title": f"Original {uuid4().hex[:8]}"}
    )

    assert response.status == 200
    task_id = response.json()["id"]

    update_response = api.put(
        f"/tasks/{task_id}",
        data={
            "title": "Updated by Playwright",
            "completed": True
        }
    )

    assert update_response.status == 200
    assert update_response.json()["title"] == "Updated by Playwright"
    assert update_response.json()["completed"] is True

    api.delete(f"/tasks/{task_id}")


# E2E FLOW 3: Delete a task
def test_e2e_delete_task(api):
    response = api.post(
        "/tasks",
        data={"title": f"Delete {uuid4().hex[:8]}"}
    )

    assert response.status == 200
    task_id = response.json()["id"]

    delete_response = api.delete(f"/tasks/{task_id}")

    assert delete_response.status == 200
    assert delete_response.json()["message"] == "Task deleted successfully"

    get_response = api.get(f"/tasks/{task_id}")

    assert get_response.status == 404
