#!/usr/bin/env python3

import pytest
from datetime import datetime, date, time, timedelta
import getpass

from src.code import ToDoApp

TEST_USERID = 999999

# --- Fixtures ---

@pytest.fixture(scope="session")
def test_todo_app():
    """Creates a single connection for the session."""
    username = input("MySQL username: ")
    password = getpass.getpass("MySQL password: ")
    app = ToDoApp(username=username, password=password)
    yield app
    app.disconnect()

@pytest.fixture
def clean_todo_for_today(test_todo_app):
    """Clears table only for the test user and sets the test userid."""
    app = test_todo_app
    with app.conn.cursor() as cursor:
        cursor.execute("DELETE FROM ToDoData WHERE userid=%s", (TEST_USERID,))
    app.conn.commit()
    app.userid = TEST_USERID
    return app

# --- Helper ---

def insert_task(app, item, started=None, due=None, done=None, userid=None):
    """Insert a task directly into the DB for testing."""
    if userid is None:
        userid = app.userid
    with app.conn.cursor() as cursor:
        cursor.execute(
            "INSERT INTO ToDoData (userid, item, started, due, done) VALUES (%s, %s, %s, %s, %s)",
            (userid, item, started, due, done)
        )
    app.conn.commit()

# --- Tests for today() ---

def test_today_empty(clean_todo_for_today):
    """Empty table returns empty list."""
    tasks = list(clean_todo_for_today.today())
    assert tasks == []

def test_today_no_userid_raises(clean_todo_for_today):
    """Missing userid raises RuntimeError."""
    app = clean_todo_for_today
    app.userid = None
    import re
    with pytest.raises(RuntimeError, match=re.escape("User ID is not set")):
        app.today()

def test_today_pending_only(clean_todo_for_today):
    """Returns only pending tasks due today for the current userid."""
    app = clean_todo_for_today
    today_start = datetime.combine(date.today(), time.min)
    insert_task(app, "task_today_1", due=today_start)
    insert_task(app, "task_today_2", due=today_start + timedelta(hours=12))
    insert_task(app, "task_done", due=today_start, done=today_start)
    insert_task(app, "task_yesterday", due=today_start - timedelta(days=1))
    insert_task(app, "task_tomorrow", due=today_start + timedelta(days=1))
    insert_task(app, "task_null_due")

    tasks = list(app.today())
    names = [t[2] for t in tasks]
    assert set(names) == {"task_today_1", "task_today_2"}

def test_today_ordering_by_started(clean_todo_for_today):
    """Tasks due today are ordered by due then started."""
    app = clean_todo_for_today
    today_start = datetime.combine(date.today(), time.min)
    insert_task(app, "task_early", started=today_start, due=today_start)
    insert_task(app, "task_mid", started=today_start + timedelta(hours=1), due=today_start)
    insert_task(app, "task_late", started=today_start + timedelta(hours=2), due=today_start)

    tasks = list(app.today())
    names = [t[2] for t in tasks]
    assert names == ["task_early", "task_mid", "task_late"]

def test_today_ignores_done(clean_todo_for_today):
    """Tasks marked done are not returned."""
    app = clean_todo_for_today
    today_start = datetime.combine(date.today(), time.min)
    insert_task(app, "pending_task", due=today_start)
    insert_task(app, "completed_task", due=today_start, done=today_start)

    tasks = list(app.today())
    names = [t[2] for t in tasks]
    assert "pending_task" in names
    assert "completed_task" not in names

def test_today_ignores_null_due(clean_todo_for_today):
    """Tasks with NULL due are ignored."""
    app = clean_todo_for_today
    insert_task(app, "null_due_task")

    tasks = list(app.today())
    names = [t[2] for t in tasks]
    assert "null_due_task" not in names

def test_today_other_user_tasks_ignored(clean_todo_for_today):
    """Tasks for other users are ignored."""
    app = clean_todo_for_today
    today_start = datetime.combine(date.today(), time.min)
    insert_task(app, "other_user_task", due=today_start, userid=888888)
    insert_task(app, "current_user_task", due=today_start)

    tasks = list(app.today())
    names = [t[2] for t in tasks]
    assert names == ["current_user_task"]

def test_today_start_end_of_day(clean_todo_for_today):
    """Tasks at start and end of day are included."""
    app = clean_todo_for_today
    today = date.today()
    start_of_day = datetime.combine(today, time.min)
    end_of_day = datetime.combine(today, time.max).replace(microsecond=0)
    insert_task(app, "task_start_day", due=start_of_day)
    insert_task(app, "task_end_day", due=end_of_day)

    tasks = list(app.today())
    names = [t[2] for t in tasks]
    assert set(names) == {"task_start_day", "task_end_day"}

