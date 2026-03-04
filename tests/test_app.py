import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import app as app_module
from app import app, tasks

# --- fixtures ---
@pytest.fixture(autouse=True)
def reset_store():
    tasks.clear()
    app_module._next_id = 1
    yield
    tasks.clear()
    app_module._next_id = 1


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


# --- unit tests ---
def test_create_task_returns_task():
    task = app_module.create_task("Buy milk", "From the corner shop")
    assert task["id"] == 1
    assert task["title"] == "Buy milk"
    assert task["completed"] is False


def test_get_task_missing_returns_none():
    assert app_module.get_task(99) is None

# TTD: Implement update_task and test it
# Nonexistent task should return None
def test_update_nonexistent_task_to_completed_returns_none():
    task = app_module.update_complete_task(999)
    assert task is None

# Existing task should toggle completed status
def test_update_task_to_completed_returns_true():
    app_module.create_task("Completed Task 2")
    result = app_module.update_complete_task(1)
    assert result is not None
    assert result["completed"] is True

def test_delete_task_removes_it():
    app_module.create_task("Temp")
    result = app_module.delete_task(1)
    assert result is not None
    assert app_module.get_task(1) is None


# --- integration tests ---

def test_list_tasks_empty(client):
    r = client.get("/tasks")
    assert r.status_code == 200
    assert r.get_json() == []


def test_add_and_list_task(client):
    client.post("/tasks", json={"title": "Write tests"})
    r = client.get("/tasks")
    assert r.status_code == 200
    data = r.get_json()
    assert len(data) == 1
    assert data[0]["title"] == "Write tests"

# Test list one task and mark it complete
def test_retrieve_and_complete_task(client):
    client.post("/tasks", json={"title": "Complete me"})
    r = client.get("/tasks/1")
    assert r.status_code == 200
    assert r.get_json()["completed"] is False

    r = client.post("/tasks/1/complete")
    assert r.status_code == 200
    assert r.get_json()["completed"] is True

def test_add_task_missing_title(client):
    r = client.post("/tasks", json={})
    assert r.status_code == 400


def test_retrieve_task_not_found(client):
    r = client.get("/tasks/999")
    assert r.status_code == 404


def test_delete_task(client):
    client.post("/tasks", json={"title": "To delete"})
    r = client.delete("/tasks/1")
    assert r.status_code == 200
    assert r.get_json()["deleted"] == 1
