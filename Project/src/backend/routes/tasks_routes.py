from flask import Blueprint, request, jsonify
from src.backend.stores.task_store import TaskStore
from src.backend.services.task_service import TaskService
from datetime import date, timedelta

bp = Blueprint("tasks", __name__)

USER_ID = 1   # temporary user until auth

@bp.get("/tasks")
def list_tasks():
    tasks = TaskStore.fetch_all(USER_ID)
    return jsonify([t.to_dict() for t in tasks])

@bp.post("/tasks")
def create_task():
    payload = request.get_json()
    task = TaskStore.create(USER_ID, payload)
    return task.to_dict(), 201

@bp.put("/tasks/<int:task_id>")
def update_task(task_id):
    payload = request.get_json()
    task = TaskStore.update(task_id, USER_ID, payload)
    if not task:
        return {"error": "Task not found"}, 404
    return task.to_dict()

@bp.delete("/tasks/<int:task_id>")
def delete_task(task_id):
    if TaskStore.delete(task_id, USER_ID):
        return "", 204
    return {"error": "Task not found"}, 404

@bp.get("/tasks/today")
def today():
    tasks = TaskStore.fetch_all(USER_ID)
    today_date = date.today()
    result = [t.to_dict() for t in tasks if t.due_date == today_date]
    return {"label": "today", "date": today_date.isoformat(), "tasks": result}

@bp.get("/tasks/tomorrow")
def tomorrow():
    tasks = TaskStore.fetch_all(USER_ID)
    target = date.today() + timedelta(days=1)
    result = [t.to_dict() for t in tasks if t.due_date == target]
    return {"label": "tomorrow", "date": target.isoformat(), "tasks": result}

@bp.get("/tasks/next")
def tasks_next():
    tasks = TaskStore.fetch_all(USER_ID)
    upcoming = [t.to_dict() for t in TaskService.upcoming(tasks)]
    return {"label": "next", "tasks": upcoming}
