import unittest
from unittest.mock import MagicMock, patch
from datetime import datetime, timedelta
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))
from code import ToDoApp


def make_context_cursor(cursor_obj):
    """Helper that wraps a mock cursor in a working context manager."""
    ctx = MagicMock()
    ctx.__enter__.return_value = cursor_obj
    ctx.__exit__.return_value = False
    return ctx


class TestTomorrowFunction(unittest.TestCase):

    def setUp(self):
        # Create app instance without triggering __init__
        self.app = ToDoApp.__new__(ToDoApp)
        self.app.conn = MagicMock()
        self.app.userid = "testuser"

    def test_no_connection(self):
        self.app.conn = None
        result = self.app.tomorrow()
        self.assertEqual(result, [])

    def test_no_userid(self):
        self.app.userid = None
        result = self.app.tomorrow()
        self.assertEqual(result, [])

    @patch("todocode.datetime")
    def test_retrieves_tasks_due_tomorrow(self, mock_dt):
        # Mock datetime.now()
        mock_now = datetime(2025, 11, 10, 14, 0, 0)
        mock_dt.now.return_value = mock_now
        mock_dt.min = datetime.min
        mock_dt.combine = datetime.combine
        mock_dt.side_effect = lambda *args, **kw: datetime(*args, **kw)

        tomorrow_date = mock_now.date() + timedelta(days=1)
        tomorrow_start = datetime.combine(tomorrow_date, datetime.min.time())

        # Mock cursor rows
        mock_cursor = MagicMock()
        rows = [
            {"id": 1, "userid": "testuser", "item": "A", "type": "w",
             "started": tomorrow_start, "due": tomorrow_start + timedelta(hours=5), "done": None},
            {"id": 2, "userid": "testuser", "item": "B", "type": "p",
             "started": tomorrow_start, "due": tomorrow_start + timedelta(hours=10), "done": None},
        ]
        mock_cursor.fetchall.return_value = rows

        # Proper context manager mock
        self.app.conn.cursor.return_value = make_context_cursor(mock_cursor)

        result = self.app.tomorrow()

        self.assertEqual(result, rows)
        mock_cursor.execute.assert_called_once()

    @patch("todocode.datetime")
    def test_filters_by_userid(self, mock_dt):
        mock_dt.now.return_value = datetime(2025, 11, 10)
        mock_dt.min = datetime.min
        mock_dt.combine = datetime.combine

        mock_cursor = MagicMock()
        mock_cursor.fetchall.return_value = []
        self.app.conn.cursor.return_value = make_context_cursor(mock_cursor)

        self.app.userid = "abc123"
        self.app.tomorrow()

        # Check userid passed into SQL
        args = mock_cursor.execute.call_args[0][1]
        self.assertEqual(args[0], "abc123")

    @patch("todocode.datetime")
    def test_returns_empty_when_no_tasks(self, mock_dt):
        mock_dt.now.return_value = datetime(2025, 11, 10)
        mock_dt.min = datetime.min
        mock_dt.combine = datetime.combine

        mock_cursor = MagicMock()
        mock_cursor.fetchall.return_value = []
        self.app.conn.cursor.return_value = make_context_cursor(mock_cursor)

        result = self.app.tomorrow()
        self.assertEqual(result, [])

    @patch("todocode.datetime")
    def test_handles_database_error(self, mock_dt):
        mock_dt.now.return_value = datetime(2025, 11, 10)
        mock_dt.min = datetime.min
        mock_dt.combine = datetime.combine

        mock_cursor = MagicMock()
        import pymysql
        mock_cursor.execute.side_effect = pymysql.Error("DB fail")
        self.app.conn.cursor.return_value = make_context_cursor(mock_cursor)

        result = self.app.tomorrow()
        self.assertEqual(result, [])

    @patch("todocode.datetime")
    def test_orders_correctly(self, mock_dt):
        mock_now = datetime(2025, 11, 10)
        mock_dt.now.return_value = mock_now
        mock_dt.min = datetime.min
        mock_dt.combine = datetime.combine

        tomorrow_date = mock_now.date() + timedelta(days=1)
        t0 = datetime.combine(tomorrow_date, datetime.min.time())

        row1 = {"id": 1, "due": t0 + timedelta(hours=1), "started": t0, "item": "early"}
        row2 = {"id": 2, "due": t0 + timedelta(hours=3), "started": t0, "item": "late"}

        mock_cursor = MagicMock()
        mock_cursor.fetchall.return_value = [row1, row2]
        self.app.conn.cursor.return_value = make_context_cursor(mock_cursor)

        result = self.app.tomorrow()

        query = mock_cursor.execute.call_args[0][0]
        self.assertIn("ORDER BY due ASC, started ASC", query)
        self.assertEqual(result, [row1, row2])


if __name__ == "__main__":
    unittest.main()
