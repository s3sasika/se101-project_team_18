"""Minimal Flask MVP for the Fix My Life (FML) project.

This module implements:
    - CRUD routes for student tasks (courses, assignments, exams).
    - Date-based filters (`/tasks/today`, `/tasks/tomorrow`, `/tasks/next`).
    - A lightweight dashboard endpoint exposing countdowns, panic meter,
      and completion progress.

The goal is to mirror the expectations from docs/charter.md without
requiring a full template layer or external services. The app persists data
in a local SQLite database so it can be demoed quickly on any machine.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from collections import defaultdict
from datetime import date, datetime, timedelta
from calendar import month_name
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Optional

from flask import Flask, jsonify, render_template, request, url_for, make_response
import sqlite3
import io


BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "fml_tasks.db"
DATE_FMT = "%Y-%m-%d"

app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "templates"),
    static_folder=str(BASE_DIR / "static"),
)
app.config.setdefault("DATABASE", str(DATABASE))


# --------------------------------------------------------------------------- #
# Data helpers


@dataclass
class Task:
    id: int
    course: str
    title: str
    task_type: str
    due_date: date
    completed: bool

    @property
    def days_left(self) -> int:
        return (self.due_date - date.today()).days

    @property
    def is_due_soon(self) -> bool:
        return self.days_left <= 3

    def to_dict(self) -> dict:
        payload = asdict(self)
        payload["due_date"] = self.due_date.isoformat()
        payload["days_left"] = self.days_left
        payload["status"] = "complete" if self.completed else (
            "due" if self.days_left < 0 else "open"
        )
        payload["is_due_soon"] = self.is_due_soon
        payload["difficulty"] = self.difficulty
        return payload

    @property
    def difficulty(self) -> str:
        """Derive a lightweight difficulty tag from the task metadata."""
        text = f"{self.task_type} {self.title}".lower()
        if any(keyword in text for keyword in ("exam", "final", "midterm", "presentation")):
            return "High"
        if any(keyword in text for keyword in ("project", "paper", "essay", "lab")):
            return "Medium"
        if any(keyword in text for keyword in ("quiz", "reading", "practice", "prep")):
            return "Low"
        return "Medium"


def get_connection() -> sqlite3.Connection:
    db_path = app.config.get("DATABASE", str(DATABASE))
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Optional[str] = None) -> None:
    target_db = db_path or app.config.get("DATABASE", str(DATABASE))
    conn = sqlite3.connect(target_db)
    with conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                course TEXT NOT NULL,
                title TEXT NOT NULL,
                task_type TEXT NOT NULL,
                due_date TEXT NOT NULL,
                completed INTEGER NOT NULL DEFAULT 0
            )
            """
        )
        seed_demo_data(conn)
    conn.close()


def row_to_task(row: sqlite3.Row) -> Task:
    return Task(
        id=row["id"],
        course=row["course"],
        title=row["title"],
        task_type=row["task_type"],
        due_date=datetime.strptime(row["due_date"], DATE_FMT).date(),
        completed=bool(row["completed"]),
    )


def fetch_tasks(where_clause: str = "", params: Optional[Iterable] = None) -> List[Task]:
    params = params or []
    conn = get_connection()
    query = """
        SELECT id, course, title, task_type, due_date, completed
        FROM tasks
    """
    if where_clause:
        query += f" WHERE {where_clause} "
    query += " ORDER BY due_date ASC;"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [row_to_task(row) for row in rows]


def get_task(task_id: int) -> Optional[Task]:
    conn = get_connection()
    row = conn.execute(
        """
        SELECT id, course, title, task_type, due_date, completed
        FROM tasks
        WHERE id = ?
        """,
        (task_id,),
    ).fetchone()
    conn.close()
    return row_to_task(row) if row else None


def parse_due_date(value: str) -> date:
    try:
        return datetime.strptime(value, DATE_FMT).date()
    except ValueError as exc:
        raise ValueError(
            f"due_date must use {DATE_FMT} format (received {value!r})"
        ) from exc


def seed_demo_data(conn: sqlite3.Connection) -> None:
    """Populate the DB with a small, date-relative demo dataset if empty."""
    existing = conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
    if existing:
        return

    today = date.today()
    demo_tasks = [
        ("CS101", "Graph Algorithms Problem Set", "Assignment", today + timedelta(days=2), False),
        ("MATH204", "Calculus Quiz 4", "Quiz", today + timedelta(days=1), False),
        ("ENG150", "Reading Reflection: Modern Essays", "Reading", today - timedelta(days=1), False),
        ("BIO110", "Lab Report: Enzyme Kinetics", "Lab", today + timedelta(days=7), False),
        ("CS101", "Weekly Coding Lab", "Lab", today, True),
        ("HIST210", "Research Outline on Industrial Revolution", "Project", today + timedelta(days=5), False),
        ("PSY201", "Group Presentation Slides", "Presentation", today + timedelta(days=9), False),
        ("MATH204", "Office Hours Prep", "Prep", today + timedelta(days=3), True),
        ("CS101", "Midterm Exam", "Exam", today + timedelta(days=12), False),
        ("STAT330", "Data Analysis Project Milestone", "Project", today + timedelta(days=15), False),
    ]

    conn.executemany(
        """
        INSERT INTO tasks (course, title, task_type, due_date, completed)
        VALUES (?, ?, ?, ?, ?)
        """,
        [
            (course, title, task_type, due_date.isoformat(), int(completed))
            for course, title, task_type, due_date, completed in demo_tasks
        ],
    )


def upsert_task(payload: dict, task_id: Optional[int] = None) -> Task:
    required_fields = {"course", "title", "task_type", "due_date"}
    missing = required_fields - payload.keys()
    if task_id is None and missing:
        raise ValueError(f"Missing fields: {', '.join(sorted(missing))}")

    due_date = (
        parse_due_date(payload["due_date"]) if "due_date" in payload else None
    )
    completed = int(bool(payload.get("completed", False)))

    conn = get_connection()
    with conn:
        if task_id is None:
            cursor = conn.execute(
                """
                INSERT INTO tasks (course, title, task_type, due_date, completed)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    payload["course"],
                    payload["title"],
                    payload["task_type"],
                    due_date.isoformat(),
                    completed,
                ),
            )
            task_id = cursor.lastrowid
        else:
            fields = []
            params = []
            for key in ("course", "title", "task_type", "completed"):
                if key in payload:
                    fields.append(f"{key} = ?")
                    params.append(payload[key])
            if "due_date" in payload:
                fields.append("due_date = ?")
                params.append(due_date.isoformat())
            if not fields:
                raise ValueError("No valid fields to update.")
            params.append(task_id)
            conn.execute(
                f"UPDATE tasks SET {', '.join(fields)} WHERE id = ?",
                params,
            )
    conn.close()
    task = get_task(task_id)
    assert task is not None  # Should never happen if upsert succeeded.
    return task


def delete_task(task_id: int) -> bool:
    conn = get_connection()
    with conn:
        result = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.close()
    return result.rowcount > 0


# --------------------------------------------------------------------------- #
# Metrics


def compute_progress(tasks: List[Task]) -> float:
    if not tasks:
        return 0.0
    completed = sum(1 for task in tasks if task.completed)
    return round((completed / len(tasks)) * 100, 2)


def compute_panic_meter(tasks: List[Task]) -> dict:
    if not tasks:
        return {"value": 0.0, "color": "green"}
    due_soon = sum(1 for task in tasks if task.is_due_soon and not task.completed)
    ratio = round(due_soon / len(tasks), 2)
    if ratio < 0.33:
        color = "green"
    elif ratio < 0.66:
        color = "yellow"
    else:
        color = "red"
    return {"value": ratio, "color": color}


def dashboard_payload(tasks: List[Task]) -> dict:
    return {
        "tasks": [task.to_dict() for task in tasks],
        "progress_percent": compute_progress(tasks),
        "panic_meter": compute_panic_meter(tasks),
        "total_tasks": len(tasks),
        "open_tasks": sum(1 for task in tasks if not task.completed),
        "completed_tasks": sum(1 for task in tasks if task.completed),
        "updated_at": datetime.utcnow().isoformat() + "Z",
    }


def course_breakdown(tasks: List[Task]) -> List[Dict[str, object]]:
    """Aggregate completion stats per course for richer progress views."""
    if not tasks:
        return []

    stats: Dict[str, Dict[str, int]] = defaultdict(lambda: {"total": 0, "completed": 0})
    for task in tasks:
        stats[task.course]["total"] += 1
        if task.completed:
            stats[task.course]["completed"] += 1

    breakdown = []
    for course, data in sorted(stats.items()):
        total = data["total"]
        completed = data["completed"]
        percent = round((completed / total) * 100, 1) if total else 0.0
        breakdown.append(
            {
                "course": course,
                "total": total,
                "completed": completed,
                "open": total - completed,
                "percent": percent,
            }
        )
    return breakdown


def monthly_report(tasks: List[Task]) -> List[Dict[str, object]]:
    """Create a chronological summary of work due each month."""
    if not tasks:
        return []

    buckets: Dict[date, List[Task]] = defaultdict(list)
    for task in tasks:
        month_anchor = task.due_date.replace(day=1)
        buckets[month_anchor].append(task)

    report = []
    for month_anchor in sorted(buckets.keys()):
        month_tasks = buckets[month_anchor]
        total = len(month_tasks)
        completed = sum(1 for task in month_tasks if task.completed)
        overdue = sum(1 for task in month_tasks if not task.completed and task.days_left < 0)
        report.append(
            {
                "label": f"{month_name[month_anchor.month]} {month_anchor.year}",
                "year": month_anchor.year,
                "month": month_anchor.month,
                "total": total,
                "completed": completed,
                "open": total - completed,
                "overdue": overdue,
                "tasks": [task.to_dict() for task in month_tasks],
            }
        )
    return report


def calendar_grid(tasks: List[Task], anchor: Optional[date] = None) -> Dict[str, object]:
    """Build a month grid for a calendar view."""
    anchor = anchor or date.today().replace(day=1)
    month_start = anchor.replace(day=1)
    start_weekday = month_start.weekday()  # Monday = 0
    # start from Monday of the first week shown
    cursor = month_start - timedelta(days=start_weekday)
    weeks = []
    while True:
        week = []
        for _ in range(7):
            day_tasks = [
                task.to_dict() for task in tasks if task.due_date == cursor
            ]
            week.append(
                {
                    "date": cursor.isoformat(),
                    "label": cursor.day,
                    "is_current_month": cursor.month == month_start.month,
                    "is_today": cursor == date.today(),
                    "tasks": day_tasks,
                }
            )
            cursor += timedelta(days=1)
        weeks.append(week)
        if cursor.month != month_start.month and cursor.weekday() == 0:
            break
    return {
        "month_label": f"{month_name[month_start.month]} {month_start.year}",
        "weeks": weeks,
    }


def tasks_to_csv(tasks: List[Task]) -> str:
    """Create a lightweight CSV export for sharing tasks."""
    def _escape(value: object) -> str:
        text = str(value)
        text = text.replace('"', '""')
        return f'"{text}"'

    output = io.StringIO()
    output.write("id,course,title,task_type,due_date,completed\n")
    for task in tasks:
        output.write(
            ",".join(
                [
                    str(task.id),
                    _escape(task.course),
                    _escape(task.title),
                    _escape(task.task_type),
                    task.due_date.isoformat(),
                    str(int(task.completed)),
                ]
            )
            + "\n"
        )
    return output.getvalue()


def aggregate_by(tasks: List[Task], accessor: Callable[[Task], str]) -> List[Dict[str, object]]:
    """Generic helper to build chart-friendly label/value pairs."""
    counts: Dict[str, int] = defaultdict(int)
    for task in tasks:
        label = accessor(task)
        counts[label] += 1
    total = sum(counts.values()) or 1
    return [
        {
            "label": label,
            "value": value,
            "percent": round((value / total) * 100, 1),
        }
        for label, value in sorted(counts.items(), key=lambda item: item[0])
    ]


# --------------------------------------------------------------------------- #
# Routes


@app.route("/health")
def health() -> tuple:
    return {"status": "ok"}, 200


@app.route("/tasks", methods=["GET"])
def list_tasks():
    return jsonify([task.to_dict() for task in fetch_tasks()])


@app.route("/tasks", methods=["POST"])
def create_task():
    payload = request.get_json(force=True, silent=True) or {}
    try:
        task = upsert_task(payload)
    except ValueError as exc:
        return {"error": str(exc)}, 400
    return task.to_dict(), 201


@app.route("/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id: int):
    if not get_task(task_id):
        return {"error": f"Task {task_id} not found"}, 404
    payload = request.get_json(force=True, silent=True) or {}
    try:
        task = upsert_task(payload, task_id=task_id)
    except ValueError as exc:
        return {"error": str(exc)}, 400
    return task.to_dict()


@app.route("/tasks/<int:task_id>", methods=["DELETE"])
def remove_task(task_id: int):
    if delete_task(task_id):
        return "", 204
    return {"error": f"Task {task_id} not found"}, 404


def _tasks_for_exact_date(target_date: date) -> List[Task]:
    return fetch_tasks("DATE(due_date) = ?", (target_date.isoformat(),))


def _date_filter_route(target_date: date, label: str):
    tasks = _tasks_for_exact_date(target_date)
    return {
        "label": label,
        "date": target_date.isoformat(),
        "tasks": [task.to_dict() for task in tasks],
    }


@app.route("/tasks/today", methods=["GET"])
def tasks_today():
    return _date_filter_route(date.today(), "today")


@app.route("/tasks/tomorrow", methods=["GET"])
def tasks_tomorrow():
    return _date_filter_route(date.today() + timedelta(days=1), "tomorrow")


def upcoming_tasks(limit: int = 3) -> List[Task]:
    tasks = fetch_tasks("completed = 0")
    return [task for task in tasks if task.days_left >= 0][:limit]


@app.route("/tasks/next", methods=["GET"])
def tasks_next():
    upcoming = [task.to_dict() for task in upcoming_tasks()]
    return {"label": "next", "tasks": upcoming}


@app.route("/dashboard", methods=["GET"])
def dashboard():
    tasks = fetch_tasks()
    payload = dashboard_payload(tasks)
    return jsonify(payload)


@app.route("/", methods=["GET"])
def home():
    tasks = fetch_tasks()
    payload = dashboard_payload(tasks)
    today_data = _date_filter_route(date.today(), "today")
    tomorrow_data = _date_filter_route(date.today() + timedelta(days=1), "tomorrow")
    upcoming = [task.to_dict() for task in upcoming_tasks()]
    open_tasks = [task for task in payload["tasks"] if task["status"] != "complete"]
    countdown_target = next(
        (task for task in open_tasks if task["days_left"] >= 0),
        open_tasks[0] if open_tasks else None,
    )
    return render_template(
        "dashboard.html",
        dashboard=payload,
        today=today_data,
        tomorrow=tomorrow_data,
        upcoming=upcoming,
        countdown_target=countdown_target,
        active_page="home",
    )


@app.route("/pages/tasks", methods=["GET"])
def tasks_page():
    tasks = fetch_tasks()
    summary = {
        "total": len(tasks),
        "open": sum(1 for task in tasks if not task.completed),
        "completed": sum(1 for task in tasks if task.completed),
        "due_soon": sum(1 for task in tasks if task.is_due_soon and not task.completed),
    }
    upcoming = [task.to_dict() for task in upcoming_tasks(limit=5)]
    status_mix = aggregate_by(
        tasks,
        lambda task: "Complete"
        if task.completed
        else ("Overdue" if task.days_left < 0 else "Open"),
    )
    type_mix = aggregate_by(tasks, lambda task: task.task_type.title())
    return render_template(
        "tasks.html",
        summary=summary,
        tasks=[task.to_dict() for task in tasks],
        upcoming=upcoming,
        status_mix=status_mix,
        type_mix=type_mix,
        active_page="tasks",
    )


@app.route("/calendar", methods=["GET"])
def calendar_page():
    tasks = fetch_tasks()
    year = request.args.get("year", type=int)
    month = request.args.get("month", type=int)
    anchor = None
    if year and month and 1 <= month <= 12:
        try:
            anchor = date(year, month, 1)
        except ValueError:
            anchor = None
    month_anchor = anchor or date.today().replace(day=1)
    calendar = calendar_grid(tasks, anchor=month_anchor)
    previous_month = (month_anchor - timedelta(days=1)).replace(day=1)
    next_month = (month_anchor + timedelta(days=32)).replace(day=1)
    tasks_payload = [task.to_dict() for task in tasks]
    current_month_tasks = [
        task.to_dict()
        for task in tasks
        if task.due_date.year == month_anchor.year and task.due_date.month == month_anchor.month
    ]
    return render_template(
        "calendar.html",
        calendar=calendar,
        tasks=tasks_payload,
        current_month_tasks=current_month_tasks,
        previous_month=previous_month,
        next_month=next_month,
        active_page="calendar",
    )


@app.route("/admin", methods=["GET"])
def admin_page():
    tasks = fetch_tasks()
    payload = dashboard_payload(tasks)
    type_mix = aggregate_by(tasks, lambda task: task.task_type.title())
    course_mix = course_breakdown(tasks)
    overdue = [task for task in payload["tasks"] if task["status"] == "due"]
    due_this_week = [
        task
        for task in payload["tasks"]
        if task["status"] != "complete" and task["days_left"] >= 0 and task["days_left"] <= 7
    ]
    recent_activity = payload["tasks"][:6]
    return render_template(
        "admin.html",
        dashboard=payload,
        type_mix=type_mix,
        course_mix=course_mix,
        overdue=overdue,
        due_this_week=due_this_week,
        recent_activity=recent_activity,
        active_page="admin",
    )


def _render_auth_page(mode: str, message: Optional[str] = None, form_data: Optional[dict] = None):
    return render_template(
        "auth.html",
        mode=mode,
        message=message,
        form_data=form_data or {},
        active_page="auth",
    )


@app.route("/auth/login", methods=["GET", "POST"])
def login_page():
    if request.method == "GET":
        return _render_auth_page("login")
    email = request.form.get("email", "").strip()
    message = (
        "Login submitted. This preview stores credentials after the database is wired up."
        if email
        else "Please provide your school email to continue."
    )
    return _render_auth_page("login", message=message, form_data={"email": email})


@app.route("/auth/signup", methods=["GET", "POST"])
def signup_page():
    if request.method == "GET":
        return _render_auth_page("signup")
    email = request.form.get("email", "").strip()
    name = request.form.get("name", "").strip()
    message = (
        "Account created (preview). We'll finalize this flow once persistence is enabled."
        if email and name
        else "Name and email are required to start your workspace."
    )
    return _render_auth_page("signup", message=message, form_data={"email": email, "name": name})


@app.route("/auth/logout", methods=["POST", "GET"])
def logout_page():
    return _render_auth_page("logout", message="You have been signed out (front-end only).")


@app.route("/export/<string:fmt>", methods=["GET"])
def export_tasks(fmt: str):
    tasks = fetch_tasks()
    if fmt.lower() == "json":
        return jsonify([task.to_dict() for task in tasks])
    if fmt.lower() == "csv":
        csv_body = tasks_to_csv(tasks)
        response = make_response(csv_body)
        response.headers["Content-Type"] = "text/csv"
        response.headers["Content-Disposition"] = 'attachment; filename="tasks_export.csv"'
        return response
    return {"error": "Unsupported export format"}, 400


@app.route("/progress", methods=["GET"])
def progress_page():
    tasks = fetch_tasks()
    payload = dashboard_payload(tasks)
    breakdown = course_breakdown(tasks)
    difficulty_mix = aggregate_by(tasks, lambda task: task.difficulty)
    compare_data = {
        "subject": aggregate_by(tasks, lambda task: task.course),
        "difficulty": difficulty_mix,
        "type": aggregate_by(tasks, lambda task: task.task_type.title()),
        "status": aggregate_by(
            tasks,
            lambda task: "Complete"
            if task.completed
            else ("Overdue" if task.days_left < 0 else "Open"),
        ),
    }
    return render_template(
        "progress.html",
        dashboard=payload,
        course_breakdown=breakdown,
        difficulty_mix=difficulty_mix,
        compare_data=compare_data,
        active_page="progress",
    )


@app.route("/reports/monthly", methods=["GET"])
def monthly_report_page():
    tasks = fetch_tasks()
    report = monthly_report(tasks)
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


def create_app(test_config: Optional[dict] = None) -> Flask:
    """Application factory for tests."""
    if test_config:
        app.config.update(test_config)
    init_db(app.config.get("DATABASE"))
    return app


# Initialize DB when module is imported so standalone `flask run` works.
init_db(str(DATABASE))


if __name__ == "__main__":
    app.run(debug=True)
