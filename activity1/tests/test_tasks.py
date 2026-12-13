
from unittest.mock import patch


AUTH_HEADERS = {
    "Authorization": "Bearer test-secret"
}


# 1. CREATE TASK
def test_create_task(client):
    response = client.post(
        "/tasks",
        json={
            "title": "Learn Pytest",
            "description": "Practice FastAPI testing"
        },
        headers=AUTH_HEADERS
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == 1
    assert data["title"] == "Learn Pytest"
    assert data["description"] == "Practice FastAPI testing"
    assert data["completed"] is False


# 2. READ ALL TASKS
def test_read_all_tasks(client):
    client.post(
        "/tasks",
        json={"title": "Task One", "description": "First task"},
        headers=AUTH_HEADERS
    )

    client.post(
        "/tasks",
        json={"title": "Task Two", "description": "Second task"},
        headers=AUTH_HEADERS
    )

    response = client.get("/tasks", headers=AUTH_HEADERS)

    assert response.status_code == 200
    assert len(response.json()) == 2


# 3. READ SINGLE TASK
def test_read_single_task(client):
    create_response = client.post(
        "/tasks",
        json={"title": "Testing", "description": "Test details"},
        headers=AUTH_HEADERS
    )

    task_id = create_response.json()["id"]

    response = client.get(
        f"/tasks/{task_id}",
        headers=AUTH_HEADERS
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Testing"


# 4. UPDATE TASK
def test_update_task(client):
    create_response = client.post(
        "/tasks",
        json={"title": "Old Title", "description": "Old description"},
        headers=AUTH_HEADERS
    )

    task_id = create_response.json()["id"]

    response = client.put(
        f"/tasks/{task_id}",
        json={
            "title": "Updated Title",
            "completed": True
        },
        headers=AUTH_HEADERS
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Updated Title"
    assert response.json()["completed"] is True


# 5. DELETE TASK
def test_delete_task(client):
    create_response = client.post(
        "/tasks",
        json={"title": "Delete Me"},
        headers=AUTH_HEADERS
    )

    task_id = create_response.json()["id"]

    response = client.delete(
        f"/tasks/{task_id}",
        headers=AUTH_HEADERS
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Task deleted successfully"

    get_response = client.get(
        f"/tasks/{task_id}",
        headers=AUTH_HEADERS
    )

    assert get_response.status_code == 404


# 6. AUTHENTICATION TESTS
def test_missing_authentication(client):
    response = client.get("/tasks")

    assert response.status_code == 401


def test_invalid_authentication(client):
    response = client.get(
        "/tasks",
        headers={"Authorization": "Bearer wrong-token"}
    )

    assert response.status_code == 403


# 7. MOCK LLM CALL
def test_summarize_with_mock_llm(client):
    with patch(
        "app.main.call_llm",
        return_value="This is a mocked summary."
    ) as mock_llm:

        response = client.post(
            "/summarize",
            params={"text": "This is a long text to summarize."},
            headers=AUTH_HEADERS
        )

        assert response.status_code == 200
        assert response.json()["summary"] == "This is a mocked summary."

        mock_llm.assert_called_once_with(
            "This is a long text to summarize."
        )
