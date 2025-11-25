from __future__ import annotations

import importlib.util
from datetime import date, timedelta
from pathlib import Path
from typing import Dict

import pytest


def load_app_module():
    """Dynamically import Project/src/app.py without package boilerplate."""
    project_root = Path(__file__).resolve().parents[1]
    module_path = project_root / "Project" / "src" / "app.py"
    spec = importlib.util.spec_from_file_location("fml_app", module_path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)  # type: ignore[attr-defined]
    return module


fml_app = load_app_module()


@pytest.fixture()
def client(tmp_path):
    db_path = tmp_path / "test_tasks.db"
    app = fml_app.create_app({"TESTING": True, "DATABASE": str(db_path)})
    with app.test_client() as client:
        yield client


def create_payload(**overrides) -> Dict:
    today = date.today()
    payload = {
        "course": "CS101",
        "title": "Homework 1",
        "task_type": "assignment",
        "due_date": today.isoformat(),
        "completed": False,
    }
    payload.update(overrides)
    return payload


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_task_crud_flow(client):
    # Create
    create_resp = client.post("/tasks", json=create_payload())
    assert create_resp.status_code == 201
    task_id = create_resp.get_json()["id"]

    # Read
    list_resp = client.get("/tasks")
    assert list_resp.status_code == 200
    assert len(list_resp.get_json()) == 1

    # Update
    update_resp = client.put(
        f"/tasks/{task_id}",
        json={"completed": True, "title": "Homework 1 (updated)"},
    )
    assert update_resp.status_code == 200
    assert update_resp.get_json()["completed"] is True
    assert update_resp.get_json()["title"].endswith("(updated)")

    # Delete
    delete_resp = client.delete(f"/tasks/{task_id}")
    assert delete_resp.status_code == 204
    assert client.get("/tasks").get_json() == []


def test_date_filters_and_dashboard_metrics(client):
    today = date.today()
    tomorrow = today + timedelta(days=1)
    upcoming = today + timedelta(days=5)

    client.post("/tasks", json=create_payload(title="Today task"))
    client.post(
        "/tasks",
        json=create_payload(title="Tomorrow task", due_date=tomorrow.isoformat()),
    )
    client.post(
        "/tasks",
        json=create_payload(title="Future exam", task_type="exam", due_date=upcoming.isoformat()),
    )

    # Mark one task complete to influence progress
    tasks = client.get("/tasks").get_json()
    client.put(f"/tasks/{tasks[0]['id']}", json={"completed": True})

    today_resp = client.get("/tasks/today")
    assert today_resp.status_code == 200
    assert len(today_resp.get_json()["tasks"]) == 1

    tomorrow_resp = client.get("/tasks/tomorrow")
    assert tomorrow_resp.status_code == 200
    assert len(tomorrow_resp.get_json()["tasks"]) == 1

    next_resp = client.get("/tasks/next")
    assert next_resp.status_code == 200
    assert len(next_resp.get_json()["tasks"]) >= 2

    dashboard_resp = client.get("/dashboard")
    dashboard = dashboard_resp.get_json()
    assert dashboard_resp.status_code == 200
    assert dashboard["total_tasks"] == 3
    assert dashboard["completed_tasks"] == 1
    assert 0 <= dashboard["panic_meter"]["value"] <= 1


def test_homepage_renders_template(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Fix My Life" in response.data
