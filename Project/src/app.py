"""Minimal Flask MVP for the Fix My Life (FML) project.

This module implements:
    - CRUD routes for student tasks (courses, assignments, exams).
    - Date-based filters (`/tasks/today`, `/tasks/tomorrow`, `/tasks/next`).
    - A lightweight dashboard endpoint exposing countdowns, panic meter,
      and completion progress.

The goal is to mirror the expectations from docs/charter.md without
requiring a full template layer or external services. The app persists data
in a MySQL database on riku.shoshin.uwaterloo.ca.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from collections import defaultdict
from datetime import date, datetime, timedelta
from calendar import month_name
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Optional

from flask import Flask, jsonify, render_template, request, url_for, make_response, session, redirect
import pymysql
from pymysql.cursors import DictCursor
import io


BASE_DIR = Path(__file__).resolve().parent
DATE_FMT = "%Y-%m-%d"

# MySQL Database Configuration
DB_HOST = "riku.shoshin.uwaterloo.ca"
DB_NAME = "SE101_Team_18"
DB_USER = "s3sasika"
DB_PASSWORD = "password"

app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "templates"),
    static_folder=str(BASE_DIR / "static"),
)
app.secret_key = "fml-secret-key-change-in-production"


# --------------------------------------------------------------------------- #
# User/Session helpers

def get_current_user_id() -> Optional[int]:
    """Get the current logged-in user ID from session, or None if not logged in."""
    return session.get("user_id", None)


def is_logged_in() -> bool:
    """Check if user is logged in."""
    return "user_id" in session


def login_required(f):
    """Decorator to require login for a route."""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not is_logged_in():
            return redirect(url_for("login_page"))
        return f(*args, **kwargs)
    return decorated_function


def get_user_by_username(username: str) -> Optional[dict]:
    """Look up a user by username."""
    conn = get_connection()
    with conn.cursor() as cursor:
        cursor.execute("SELECT * FROM Users WHERE username = %s", (username,))
        user = cursor.fetchone()
    conn.close()
    return user


def create_user(username: str) -> int:
    """Create a new user and return their ID."""
    conn = get_connection()
    with conn.cursor() as cursor:
        cursor.execute(
            "INSERT INTO Users (username, created_at) VALUES (%s, NOW())",
            (username,)
        )
        user_id = cursor.lastrowid
    conn.close()
    return user_id


def update_last_login(user_id: int) -> None:
    """Update the user's last login timestamp."""
    conn = get_connection()
    with conn.cursor() as cursor:
        cursor.execute(
            "UPDATE Users SET last_login = NOW() WHERE id = %s",
            (user_id,)
        )
    conn.close()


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


def get_connection():
    """Get a MySQL database connection."""
    return pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        cursorclass=DictCursor,
        autocommit=True
    )


def init_db() -> None:
    """Initialize database - tables should already exist from schema.sql"""
    # Tables are created via build/schema.sql, this just verifies connection
    try:
        conn = get_connection()
        conn.close()
        print(f"Connected to MySQL database '{DB_NAME}' on {DB_HOST}")
    except pymysql.Error as e:
        print(f"Database connection failed: {e}")


def row_to_task(row: dict) -> Task:
    """Convert a MySQL row to a Task object."""
    # Handle due date - could be datetime object or string
    due = row["due"]
    if isinstance(due, str):
        due_date = datetime.strptime(due, DATE_FMT).date()
    elif isinstance(due, datetime):
        due_date = due.date()
    else:
        due_date = due  # Already a date object
    
    # Extract course from item or use type as fallback
    item = row["item"]
    if ":" in item:
        course = item.split(":")[0].strip()
        title = item.split(":", 1)[1].strip()
    else:
        course = row["type"]
        title = item
    
    return Task(
        id=row["id"],
        course=course,
        title=title,
        task_type=row["type"],
        due_date=due_date,
        completed=bool(row["done"]),
    )


def fetch_tasks(where_clause: str = "", params: Optional[Iterable] = None) -> List[Task]:
    """Fetch tasks from MySQL database."""
    user_id = get_current_user_id()
    if user_id is None:
        return []  # Not logged in, return empty list
    
    params = params or []
    conn = get_connection()
    query = f"""
        SELECT id, userid, item, type, started, due, done
        FROM ToDoData
        WHERE userid = %s
    """
    query_params = [user_id]
    if where_clause:
        query += f" AND {where_clause} "
        query_params.extend(params)
    query += " ORDER BY due ASC"
    
    with conn.cursor() as cursor:
        cursor.execute(query, query_params)
        rows = cursor.fetchall()
    conn.close()
    return [row_to_task(row) for row in rows]


def get_task(task_id: int) -> Optional[Task]:
    """Get a single task by ID."""
    user_id = get_current_user_id()
    if user_id is None:
        return None  # Not logged in
    
    conn = get_connection()
    with conn.cursor() as cursor:
        cursor.execute(
            """
            SELECT id, userid, item, type, started, due, done
            FROM ToDoData
            WHERE id = %s AND userid = %s
            """,
            (task_id, user_id),
        )
        row = cursor.fetchone()
    conn.close()
    return row_to_task(row) if row else None


def parse_due_date(value: str) -> date:
    try:
        return datetime.strptime(value, DATE_FMT).date()
    except ValueError as exc:
        raise ValueError(
            f"due_date must use {DATE_FMT} format (received {value!r})"
        ) from exc


def upsert_task(payload: dict, task_id: Optional[int] = None) -> Task:
    """Create or update a task in MySQL."""
    user_id = get_current_user_id()
    if user_id is None:
        raise ValueError("Must be logged in to create/update tasks")
    
    required_fields = {"course", "title", "task_type", "due_date"}
    missing = required_fields - payload.keys()
    if task_id is None and missing:
        raise ValueError(f"Missing fields: {', '.join(sorted(missing))}")

    due_date = (
        parse_due_date(payload["due_date"]) if "due_date" in payload else None
    )
    completed = bool(payload.get("completed", False))

    conn = get_connection()
    with conn.cursor() as cursor:
        if task_id is None:
            # Create new task - combine course and title into item
            item = f"{payload['course']}: {payload['title']}"
            cursor.execute(
                """
                INSERT INTO ToDoData (userid, item, type, started, due, done)
                VALUES (%s, %s, %s, NOW(), %s, %s)
                """,
                (
                    user_id,
                    item,
                    payload["task_type"],
                    due_date,
                    datetime.now() if completed else None,
                ),
            )
            task_id = cursor.lastrowid
        else:
            # Update existing task
            fields = []
            params = []
            
            if "course" in payload and "title" in payload:
                item = f"{payload['course']}: {payload['title']}"
                fields.append("item = %s")
                params.append(item)
            elif "title" in payload:
                # Just update title part
                existing = get_task(task_id)
                if existing:
                    item = f"{existing.course}: {payload['title']}"
                    fields.append("item = %s")
                    params.append(item)
            
            if "task_type" in payload:
                fields.append("type = %s")
                params.append(payload["task_type"])
            
            if "due_date" in payload:
                fields.append("due = %s")
                params.append(due_date)
            
            if "completed" in payload:
                fields.append("done = %s")
                params.append(datetime.now() if payload["completed"] else None)
            
            if not fields:
                raise ValueError("No valid fields to update.")
            
            params.extend([task_id, user_id])
            cursor.execute(
                f"UPDATE ToDoData SET {', '.join(fields)} WHERE id = %s AND userid = %s",
                params,
            )
    conn.close()
    task = get_task(task_id)
    assert task is not None
    return task


def delete_task(task_id: int) -> bool:
    """Delete a task from MySQL."""
    user_id = get_current_user_id()
    if user_id is None:
        return False  # Not logged in
    
    conn = get_connection()
    with conn.cursor() as cursor:
        cursor.execute(
            "DELETE FROM ToDoData WHERE id = %s AND userid = %s",
            (task_id, user_id)
        )
        deleted = cursor.rowcount > 0
    conn.close()
    return deleted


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
    return fetch_tasks("DATE(due) = %s", (target_date.isoformat(),))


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
    tasks = fetch_tasks("done IS NULL")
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
    if not is_logged_in():
        return redirect(url_for("login_page"))
    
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
        current_user=session.get("username"),
    )


@app.route("/pages/tasks", methods=["GET"])
def tasks_page():
    if not is_logged_in():
        return redirect(url_for("login_page"))
    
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
        current_user=session.get("username"),
    )


@app.route("/calendar", methods=["GET"])
def calendar_page():
    if not is_logged_in():
        return redirect(url_for("login_page"))
    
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
        current_user=session.get("username"),
    )


@app.route("/admin", methods=["GET"])
def admin_page():
    if not is_logged_in():
        return redirect(url_for("login_page"))
    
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
        current_user=session.get("username"),
    )


def _render_auth_page(mode: str, message: Optional[str] = None, form_data: Optional[dict] = None):
    return render_template(
        "auth.html",
        mode=mode,
        message=message,
        form_data=form_data or {},
        current_user=session.get("username"),
        active_page="auth",
    )


@app.route("/auth/login", methods=["GET", "POST"])
def login_page():
    if request.method == "GET":
        return _render_auth_page("login")
    
    username = request.form.get("email", "").strip()  # Using email field as username
    
    if not username:
        return _render_auth_page("login", message="Please enter your username.", form_data={"email": username})
    
    # Look up user
    user = get_user_by_username(username)
    
    if user:
        # User exists - log them in
        session["user_id"] = user["id"]
        session["username"] = user["username"]
        update_last_login(user["id"])
        return redirect(url_for("home"))
    else:
        return _render_auth_page(
            "login", 
            message=f"User '{username}' not found. Please sign up first.",
            form_data={"email": username}
        )


@app.route("/auth/signup", methods=["GET", "POST"])
def signup_page():
    if request.method == "GET":
        return _render_auth_page("signup")
    
    username = request.form.get("email", "").strip()  # Using email field as username
    name = request.form.get("name", "").strip()
    
    if not username:
        return _render_auth_page("signup", message="Username is required.", form_data={"email": username, "name": name})
    
    # Check if user already exists
    existing_user = get_user_by_username(username)
    if existing_user:
        return _render_auth_page(
            "signup", 
            message=f"User '{username}' already exists. Please log in instead.",
            form_data={"email": username, "name": name}
        )
    
    # Create new user
    user_id = create_user(username)
    session["user_id"] = user_id
    session["username"] = username
    
    return redirect(url_for("home"))


@app.route("/auth/logout", methods=["POST", "GET"])
def logout_page():
    session.clear()
    return _render_auth_page("logout", message="You have been signed out successfully.")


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
    if not is_logged_in():
        return redirect(url_for("login_page"))
    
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
        current_user=session.get("username"),
    )


@app.route("/reports/monthly", methods=["GET"])
def monthly_report_page():
    if not is_logged_in():
        return redirect(url_for("login_page"))
    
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
        current_user=session.get("username"),
    )


def create_app(test_config: Optional[dict] = None) -> Flask:
    """Application factory for tests."""
    if test_config:
        app.config.update(test_config)
    init_db()
    return app


# Initialize DB connection when module is imported
init_db()


if __name__ == "__main__":
    app.run(debug=True)
