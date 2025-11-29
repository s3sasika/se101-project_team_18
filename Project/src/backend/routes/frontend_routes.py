from datetime import date, timedelta
from calendar import monthrange, month_name
from flask import Blueprint, render_template, request, session, redirect, url_for
from functools import wraps
import hashlib

from ..stores.task_store import TaskStore
from ..services.task_service import TaskService
from ..database import db

frontend_bp = Blueprint("frontend_bp", __name__)

# ---------- Auth Helpers ---------- #
def get_current_user_id():
    """Get current logged in user's ID from session"""
    return session.get('user_id')

def get_current_username():
    """Get current logged in display name from session (falls back to username)"""
    return session.get('display_name') or session.get('username')

def login_required(f):
    """Decorator to require login for a route"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not get_current_user_id():
            return redirect(url_for('frontend_bp.login_page'))
        return f(*args, **kwargs)
    return decorated_function

def hash_password(password):
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

# ---------- Landing Page ---------- #
@frontend_bp.route("/", methods=["GET"])
def landing():
    # If logged in, redirect to dashboard
    if get_current_user_id():
        return redirect(url_for('frontend_bp.home'))
    return render_template("landing.html", active_page="landing")

# ---------- Home / Dashboard ---------- #
@frontend_bp.route("/dashboard", methods=["GET"])
@login_required
def home():
    user_id = get_current_user_id()
    tasks = TaskStore.fetch_all(user_id)
    dashboard = TaskService.dashboard_payload(tasks)
    today_data = TaskService.tasks_for_date(tasks, date.today(), label="today")
    tomorrow_data = TaskService.tasks_for_date(tasks, date.today() + timedelta(days=1), label="tomorrow")
    upcoming = TaskService.upcoming_tasks(tasks, limit=3)
    recommendations = TaskService.get_study_recommendations(tasks)
    
    # Get the next upcoming task for countdown
    countdown_target = None
    upcoming_tasks = TaskService.upcoming(tasks, limit=1)
    if upcoming_tasks:
        task = upcoming_tasks[0]
        countdown_target = {
            'due_date': task.due_date.isoformat(),
            'days_left': task.days_left,
            'title': task.title
        }
    
    return render_template(
        "dashboard.html",
        dashboard=dashboard,
        today=today_data,
        tomorrow=tomorrow_data,
        upcoming=upcoming,
        countdown_target=countdown_target,
        recommendations=recommendations,
        active_page="home",
        current_user=get_current_username(),
    )

# ---------- Calendar Page ---------- #
@frontend_bp.route("/calendar", methods=["GET"])
@login_required
def calendar_page():
    user_id = get_current_user_id()
    tasks = TaskStore.fetch_all(user_id)
    
    # Get year and month from query params or use current
    today = date.today()
    year = request.args.get('year', today.year, type=int)
    month = request.args.get('month', today.month, type=int)
    
    # Build calendar data
    first_day = date(year, month, 1)
    _, days_in_month = monthrange(year, month)
    
    # Calculate previous and next month
    if month == 1:
        prev_month = date(year - 1, 12, 1)
    else:
        prev_month = date(year, month - 1, 1)
    
    if month == 12:
        next_month = date(year + 1, 1, 1)
    else:
        next_month = date(year, month + 1, 1)
    
    # Build weeks array
    weeks = []
    current_week = []
    
    # Pad start of month (Monday = 0)
    start_weekday = first_day.weekday()
    for i in range(start_weekday):
        day_date = first_day - timedelta(days=start_weekday - i)
        day_tasks = [t.to_dict() for t in tasks if t.due_date == day_date]
        current_week.append({
            'date': day_date.isoformat(),
            'label': day_date.day,
            'is_current_month': False,
            'is_today': day_date == today,
            'tasks': day_tasks
        })
    
    # Days of current month
    for day in range(1, days_in_month + 1):
        day_date = date(year, month, day)
        day_tasks = [t.to_dict() for t in tasks if t.due_date == day_date]
        current_week.append({
            'date': day_date.isoformat(),
            'label': day,
            'is_current_month': True,
            'is_today': day_date == today,
            'tasks': day_tasks
        })
        
        if len(current_week) == 7:
            weeks.append(current_week)
            current_week = []
    
    # Pad end of month
    if current_week:
        days_to_add = 7 - len(current_week)
        last_day = date(year, month, days_in_month)
        for i in range(1, days_to_add + 1):
            day_date = last_day + timedelta(days=i)
            day_tasks = [t.to_dict() for t in tasks if t.due_date == day_date]
            current_week.append({
                'date': day_date.isoformat(),
                'label': day_date.day,
                'is_current_month': False,
                'is_today': day_date == today,
                'tasks': day_tasks
            })
        weeks.append(current_week)
    
    # Tasks for current month
    current_month_tasks = [t for t in tasks if t.due_date.year == year and t.due_date.month == month]
    
    calendar_data = {
        'month_label': f"{month_name[month]} {year}",
        'weeks': weeks
    }
    
    return render_template(
        "calendar.html",
        calendar=calendar_data,
        previous_month=prev_month,
        next_month=next_month,
        current_month_tasks=current_month_tasks,
        active_page="calendar",
        current_user=get_current_username(),
    )

# ---------- Tasks Page ---------- #
@frontend_bp.route("/pages/tasks", methods=["GET"])
@login_required
def tasks_page():
    user_id = get_current_user_id()
    tasks = TaskStore.fetch_all(user_id)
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
        current_user=get_current_username(),
    )

# ---------- Progress Page ---------- #
@frontend_bp.route("/progress", methods=["GET"])
@login_required
def progress_page():
    user_id = get_current_user_id()
    tasks = TaskStore.fetch_all(user_id)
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
        current_user=get_current_username(),
    )

# ---------- Monthly Report ---------- #
@frontend_bp.route("/reports/monthly", methods=["GET"])
@login_required
def monthly_report_page():
    user_id = get_current_user_id()
    tasks = TaskStore.fetch_all(user_id)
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
        current_user=get_current_username(),
    )

# ---------- Auth Pages ---------- #
@frontend_bp.route("/login", methods=["GET", "POST"])
def login_page():
    # If already logged in, redirect to home
    if get_current_user_id():
        return redirect(url_for('frontend_bp.home'))
    
    error = None
    form_data = {}
    
    if request.method == "POST":
        username = request.form.get('email', '').strip()  # form field is named 'email' but it's username
        password = request.form.get('password', '')
        form_data = {'email': username}
        
        if not username or not password:
            error = "Please enter both username and password"
        else:
            # Check user in database
            with db.cursor() as cur:
                cur.execute("SELECT id, username, display_name, password_hash FROM Users WHERE username = %s", (username,))
                user = cur.fetchone()
            
            if user and user['password_hash'] == hash_password(password):
                # Login successful
                session['user_id'] = user['id']
                session['username'] = user['username']
                session['display_name'] = user['display_name'] or user['username']
                # Update last login
                with db.cursor() as cur:
                    cur.execute("UPDATE Users SET last_login = NOW() WHERE id = %s", (user['id'],))
                return redirect(url_for('frontend_bp.home'))
            else:
                error = "Invalid username or password"
    
    return render_template("auth.html", mode="login", active_page="login", form_data=form_data, error=error)

@frontend_bp.route("/signup", methods=["GET", "POST"])
def signup_page():
    # If already logged in, redirect to home
    if get_current_user_id():
        return redirect(url_for('frontend_bp.home'))
    
    error = None
    form_data = {}
    
    if request.method == "POST":
        display_name = request.form.get('name', '').strip()
        username = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        form_data = {'email': username, 'name': display_name}
        
        if not username or not password or not display_name:
            error = "Please fill in all fields"
        elif len(password) < 4:
            error = "Password must be at least 4 characters"
        elif password != confirm_password:
            error = "Passwords do not match"
        else:
            # Check if username already exists
            with db.cursor() as cur:
                cur.execute("SELECT id FROM Users WHERE username = %s", (username,))
                existing = cur.fetchone()
            
            if existing:
                error = "Username already taken"
            else:
                # Create new user
                with db.cursor() as cur:
                    cur.execute(
                        "INSERT INTO Users (username, display_name, password_hash, created_at) VALUES (%s, %s, %s, NOW())",
                        (username, display_name, hash_password(password))
                    )
                    user_id = cur.lastrowid
                
                # Auto-login after signup
                session['user_id'] = user_id
                session['username'] = username
                session['display_name'] = display_name
                return redirect(url_for('frontend_bp.home'))
    
    return render_template("auth.html", mode="signup", active_page="signup", form_data=form_data, error=error)

@frontend_bp.route("/logout", methods=["GET"])
def logout_page():
    session.clear()
    return redirect(url_for('frontend_bp.login_page'))

# ---------- Export ---------- #
@frontend_bp.route("/export/<fmt>", methods=["GET"])
@login_required
def export_tasks(fmt):
    from flask import Response
    import json
    import csv
    import io
    
    user_id = get_current_user_id()
    tasks = TaskStore.fetch_all(user_id)
    task_dicts = [t.to_dict() for t in tasks]
    
    if fmt == "json":
        return Response(
            json.dumps(task_dicts, indent=2),
            mimetype="application/json",
            headers={"Content-Disposition": "attachment;filename=tasks.json"}
        )
    elif fmt == "csv":
        output = io.StringIO()
        if task_dicts:
            writer = csv.DictWriter(output, fieldnames=task_dicts[0].keys())
            writer.writeheader()
            writer.writerows(task_dicts)
        return Response(
            output.getvalue(),
            mimetype="text/csv",
            headers={"Content-Disposition": "attachment;filename=tasks.csv"}
        )
    else:
        return {"error": "Invalid format"}, 400
