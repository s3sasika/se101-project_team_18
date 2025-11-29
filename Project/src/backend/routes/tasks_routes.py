from flask import Blueprint, request, jsonify, session
from ..stores.task_store import TaskStore, ValidationError
from ..services.task_service import TaskService
from datetime import date, timedelta

bp = Blueprint("tasks", __name__)

def get_current_user_id():
    """Get current logged in user's ID from session"""
    return session.get('user_id')

@bp.get("")
def list_tasks():
    """List all tasks for the current user"""
    user_id = get_current_user_id()
    if not user_id:
        return jsonify({"error": "Not authenticated"}), 401
    try:
        tasks = TaskStore.fetch_all(user_id)
        return jsonify([t.to_dict() for t in tasks]), 200
    except Exception as e:
        return jsonify({"error": "Internal server error", "details": str(e)}), 500

@bp.post("")
def create_task():
    """
    Create a new task
    Returns 201 on success, 400 for validation errors, 500 for server errors
    """
    user_id = get_current_user_id()
    if not user_id:
        return jsonify({"error": "Not authenticated"}), 401
    try:
        payload = request.get_json()
        task = TaskStore.create(user_id, payload)
        return jsonify(task.to_dict()), 201
    except ValidationError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": "Internal server error", "details": str(e)}), 500

@bp.get("/<int:task_id>")
def get_task(task_id):
    """
    Get a specific task by ID
    Returns 200 on success, 404 if not found, 500 for server errors
    """
    user_id = get_current_user_id()
    if not user_id:
        return jsonify({"error": "Not authenticated"}), 401
    try:
        task = TaskStore.get(task_id, user_id)
        if not task:
            return jsonify({"error": "Task not found or unauthorized"}), 404
        return jsonify(task.to_dict()), 200
    except Exception as e:
        return jsonify({"error": "Internal server error", "details": str(e)}), 500

@bp.put("/<int:task_id>")
def update_task(task_id):
    """
    Update a task (partial updates supported)
    Returns 200 on success, 404 if not found, 500 for server errors
    """
    user_id = get_current_user_id()
    if not user_id:
        return jsonify({"error": "Not authenticated"}), 401
    try:
        payload = request.get_json()
        print(f"[DEBUG] Update task {task_id} with payload: {payload}")
        task = TaskStore.update(task_id, user_id, payload)
        if not task:
            return jsonify({"error": "Task not found or unauthorized"}), 404
        return jsonify(task.to_dict()), 200
    except Exception as e:
        import traceback
        print(f"[ERROR] Update failed: {e}")
        traceback.print_exc()
        return jsonify({"error": "Internal server error", "details": str(e)}), 500

@bp.delete("/<int:task_id>")
def delete_task(task_id):
    """
    Delete a task
    Returns 204 on success, 404 if not found, 500 for server errors
    """
    user_id = get_current_user_id()
    if not user_id:
        return jsonify({"error": "Not authenticated"}), 401
    try:
        if TaskStore.delete(task_id, user_id):
            return "", 204
        return jsonify({"error": "Task not found or unauthorized"}), 404
    except Exception as e:
        return jsonify({"error": "Internal server error", "details": str(e)}), 500

@bp.get("/today")
def today():
    user_id = get_current_user_id()
    if not user_id:
        return jsonify({"error": "Not authenticated"}), 401
    tasks = TaskStore.fetch_all(user_id)
    today_date = date.today()
    result = [t.to_dict() for t in tasks if t.due_date == today_date]
    return jsonify({"label": "today", "date": today_date.isoformat(), "tasks": result})

@bp.get("/tomorrow")
def tomorrow():
    user_id = get_current_user_id()
    if not user_id:
        return jsonify({"error": "Not authenticated"}), 401
    tasks = TaskStore.fetch_all(user_id)
    target = date.today() + timedelta(days=1)
    result = [t.to_dict() for t in tasks if t.due_date == target]
    return jsonify({"label": "tomorrow", "date": target.isoformat(), "tasks": result})

@bp.get("/next")
def tasks_next():
    user_id = get_current_user_id()
    if not user_id:
        return jsonify({"error": "Not authenticated"}), 401
    tasks = TaskStore.fetch_all(user_id)
    upcoming = [t.to_dict() for t in TaskService.upcoming(tasks)]
    return jsonify({"label": "next", "tasks": upcoming})
