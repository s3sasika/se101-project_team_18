from flask import Blueprint, request, jsonify
from ..stores.task_store import TaskStore, ValidationError
from ..services.task_service import TaskService
from datetime import date, timedelta

bp = Blueprint("tasks", __name__)

USER_ID = 1   # temporary user until auth

@bp.get("/tasks")
def list_tasks():
    """List all tasks for the current user"""
    try:
        tasks = TaskStore.fetch_all(USER_ID)
        return jsonify([t.to_dict() for t in tasks]), 200
    except Exception as e:
        return {"error": "Internal server error", "details": str(e)}, 500

@bp.post("/tasks")
def create_task():
    """
    Create a new task
    Returns 201 on success, 400 for validation errors, 500 for server errors
    """
    try:
        payload = request.get_json()
        task = TaskStore.create(USER_ID, payload)
        return task.to_dict(), 201
    except ValidationError as e:
        return {"error": str(e)}, 400
    except Exception as e:
        return {"error": "Internal server error", "details": str(e)}, 500

@bp.get("/tasks/<int:task_id>")
def get_task(task_id):
    """
    Get a specific task by ID
    Returns 200 on success, 404 if not found, 500 for server errors
    """
    try:
        task = TaskStore.get(task_id, USER_ID)
        if not task:
            return {"error": "Task not found or unauthorized"}, 404
        return task.to_dict(), 200
    except Exception as e:
        return {"error": "Internal server error", "details": str(e)}, 500

@bp.put("/tasks/<int:task_id>")
def update_task(task_id):
    """
    Update a task (partial updates supported)
    Returns 200 on success, 404 if not found, 500 for server errors
    """
    try:
        payload = request.get_json()
        task = TaskStore.update(task_id, USER_ID, payload)
        if not task:
            return {"error": "Task not found or unauthorized"}, 404
        return task.to_dict(), 200
    except Exception as e:
        return {"error": "Internal server error", "details": str(e)}, 500

@bp.delete("/tasks/<int:task_id>")
def delete_task(task_id):
    """
    Delete a task
    Returns 204 on success, 404 if not found, 500 for server errors
    """
    try:
        if TaskStore.delete(task_id, USER_ID):
            return "", 204
        return {"error": "Task not found or unauthorized"}, 404
    except Exception as e:
        return {"error": "Internal server error", "details": str(e)}, 500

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
