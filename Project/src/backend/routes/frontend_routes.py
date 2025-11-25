from datetime import date, timedelta
from flask import Blueprint, render_template

from src.backend.stores.task_store import TaskStore
from src.backend.services.task_service import TaskService

frontend_bp = Blueprint("frontend_bp", __name__)

USER_ID = 1  # Replace with dynamic user ID if multi-user system is added

# ---------- Home / Dashboard ---------- #
@frontend_bp.route("/", methods=["GET"])
def home():
    tasks = TaskStore.fetch_all(USER_ID)
    dashboard = TaskService.dashboard_payload(tasks)
    today_data = TaskService.tasks_for_date(tasks, date.today(), label="today")
    tomorrow_data = TaskService.tasks_for_date(tasks, date.today() + timedelta(days=1), label="tomorrow")
    upcoming = TaskService.upcoming_tasks(tasks, limit=3)
    return render_template(
        "dashboard.html",
        dashboard=dashboard,
        today=today_data,
        tomorrow=tomorrow_data,
        upcoming=upcoming,
        active_page="home",
    )

# ---------- Tasks Page ---------- #
@frontend_bp.route("/pages/tasks", methods=["GET"])
def tasks_page():
    tasks = TaskStore.fetch_all(USER_ID)
    summary = {
        "total": len(tasks),
        "open": sum(1 for t in tasks if not t.completed),
        "completed": sum(1 for t in tasks if t.completed),
        "due_soon": sum(1 for t in tasks if t.is_due_soon and not t.completed),
    }
    upcoming = TaskService.upcoming_tasks(tasks, limit=5)
    status_mix = TaskService.aggregate_by_status(tasks)
    type_mix = TaskService.aggregate_by_type(tasks)
    return render_template(
        "tasks.html",
        summary=summary,
        tasks=[t.to_dict() for t in tasks],
        upcoming=upcoming,
        status_mix=status_mix,
        type_mix=type_mix,
        active_page="tasks",
    )

# ---------- Progress Page ---------- #
@frontend_bp.route("/progress", methods=["GET"])
def progress_page():
    tasks = TaskStore.fetch_all(USER_ID)
    dashboard = TaskService.dashboard_payload(tasks)
    breakdown = TaskService.course_breakdown(tasks)
    difficulty_mix = TaskService.aggregate_by_difficulty(tasks)
    compare_data = {
        "subject": TaskService.aggregate_by_course(tasks),
        "difficulty": difficulty_mix,
        "type": TaskService.aggregate_by_type(tasks),
        "status": TaskService.aggregate_by_status(tasks),
    }
    return render_template(
        "progress.html",
        dashboard=dashboard,
        course_breakdown=breakdown,
        difficulty_mix=difficulty_mix,
        compare_data=compare_data,
        active_page="progress",
    )

# ---------- Monthly Report ---------- #
@frontend_bp.route("/reports/monthly", methods=["GET"])
def monthly_report_page():
    tasks = TaskStore.fetch_all(USER_ID)
    report = TaskService.monthly_report(tasks)
    monthly_totals = [
        {"label": month["label"], "value": month["total"], "completed": month["completed"]}
        for month in report
    ]
    return render_template(
        "monthly_report.html",
        report=report,
        monthly_totals=monthly_totals,
        active_page="reports",
    )
