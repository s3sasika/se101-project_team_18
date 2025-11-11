#!/usr/bin/env python3

import pytest
from datetime import datetime, timedelta
import getpass
from src.code import ToDoApp


TEST_USERID = 999999

# --- Fixtures ---

@pytest.fixture(scope="session")
def test_todo_app():
    """Create one ToDoApp connection per test session."""
    username = input("MySQL username: ")
    password = getpass.getpass("MySQL password: ")
    app = ToDoApp(username=username, password=password)
    yield app
    app.disconnect()

@pytest.fixture
def clean_todo_for_add(test_todo_app):
    """Clear table for test user before each test and set test userid."""
    app = test_todo_app
    with app.conn.cursor() as cursor:
        cursor.execute("DELETE FROM ToDoData WHERE userid=%s", (TEST_USERID,))
    app.conn.commit()
    app.userid = TEST_USERID
    return app


# --- Helpers ---

def fetch_all_tasks(app):
    """Fetch all tasks for the test user."""
    with app.conn.cursor() as cursor:
        cursor.execute("SELECT userid, item, type, started, due, done FROM ToDoData WHERE userid=%s", (app.userid,))
        return cursor.fetchall()


# --- Tests for add() ---

def test_add_single_task(clean_todo_for_add):
    """Adding one simple task inserts exactly one row."""
    app = clean_todo_for_add
    app.add("Buy milk", type_="personal")

    tasks = fetch_all_tasks(app)
    assert len(tasks) == 1
    userid, item, type_, started, due, done = tasks[0]
    assert userid == TEST_USERID
    assert item == "Buy milk"
    assert type_ == "personal"
    assert done is None

def test_add_multiple_tasks(clean_todo_for_add):
    """Adding multiple tasks creates multiple records."""
    app = clean_todo_for_add
    app.add("Task 1")
    app.add("Task 2")
    app.add("Task 3", type_="work")

    tasks = fetch_all_tasks(app)
    items = [t[1] for t in tasks]
    assert set(items) == {"Task 1", "Task 2", "Task 3"}

def test_add_with_datetime_fields(clean_todo_for_add):
    """Started, due, and done fields are stored correctly."""
    app = clean_todo_for_add
    now = datetime.now()
    later = now + timedelta(days=1)
    app.add("Task with dates", started=now, due=later)

    tasks = fetch_all_tasks(app)
    assert len(tasks) == 1
    _, _, _, started, due, done = tasks[0]
    # Allow a few seconds of difference for MySQL timestamp rounding
    assert abs((started - now).total_seconds()) < 2
    assert abs((due - later).total_seconds()) < 2
    assert done is None

def test_add_missing_connection(monkeypatch):
    """If connection is None, add() prints an error and does not insert."""
    app = ToDoApp(username="dummy", password="dummy")
    app.conn = None
    app.userid = TEST_USERID

    # Patch print() to capture output
    printed = []
    monkeypatch.setattr("builtins.print", lambda *args, **kwargs: printed.append(args))
    app.add("No connection task")

    # Should not crash and should print an error message
    assert any("Add operation failed: no active database connection" in arg for tup in printed for arg in tup)

def test_add_missing_userid(clean_todo_for_add, monkeypatch):
    """If userid is None, add() should not insert anything."""
    app = clean_todo_for_add
    app.userid = None

    printed = []
    monkeypatch.setattr("builtins.print", lambda *args, **kwargs: printed.append(args))
    app.add("No user task")

    assert any("Add operation failed: userid is not set" in arg for tup in printed for arg in tup)
    assert fetch_all_tasks(app) == []

def test_add_sql_injection_protection(clean_todo_for_add):
    """Ensure add() uses parameterized queries (injection-safe)."""
    app = clean_todo_for_add
    malicious = "Test'); DROP TABLE ToDoData; --"
    app.add(malicious)

    tasks = fetch_all_tasks(app)
    assert len(tasks) == 1
    assert tasks[0][1] == malicious  # string is stored literally, table still exists

def test_add_commit_persists(clean_todo_for_add):
    """Inserted task persists after new connection."""
    app = clean_todo_for_add
    app.add("Persistent task")

    # Reconnect
    app.disconnect()
    app.connect(username=app.userid, password=None)  # prompt will show, adjust if needed
    with app.conn.cursor() as cursor:
        cursor.execute("SELECT item FROM ToDoData WHERE userid=%s", (TEST_USERID,))
        rows = cursor.fetchall()
    assert any("Persistent task" in r[0] for r in rows)
