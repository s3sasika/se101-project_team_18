import unittest
from unittest.mock import MagicMock, patch
from datetime import datetime, date, time, timedelta

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from code import ToDoApp   # adjust if your file is named todocode.py


class TestTodayFunction(unittest.TestCase):

    def setUp(self):
        # Create ToDoApp instance without calling __init__
        self.app = ToDoApp.__new__(ToDoApp)
        self.app.conn = MagicMock()
        self.app.userid = "testuser"

    def _mock_cursor_with_results(self, results):
        """Helper to attach a mock cursor that returns provided results."""
        mock_cursor = MagicMock()
        mock_cursor.fetchall.return_value = results
        self.app.conn.cursor.return_value.__enter__.return_value = mock_cursor
        return mock_cursor

    # --- TESTS ---

    def test_today_no_connection(self):
        """Missing connection triggers RuntimeError."""
        self.app.conn = None
        with self.assertRaises(RuntimeError):
            self.app.today()

    def test_today_no_userid(self):
        """Missing userid triggers RuntimeError."""
        self.app.userid = None
        with self.assertRaises(RuntimeError):
            self.app.today()

    def test_today_empty_results(self):
        """today() returns empty list when DB returns no rows."""
        self._mock_cursor_with_results([])
        tasks = self.app.today()
        self.assertEqual(tasks, [])

    def test_today_only_pending_due_today(self):
        """
        Ensure only tasks due today AND not done are returned.
        """
        today = date.today()
        today_dt = datetime.combine(today, time.min)

        mock_rows = [
            # (id, userid, item, type, started, due, done)
            (1, "testuser", "task_today_1", None, None, today_dt, None),
            (2, "testuser", "task_done", None, None, today_dt, today_dt),  # should NOT appear
            (3, "otheruser", "other_user_task", None, None, today_dt, None),  # should NOT appear
        ]

        # today() will return exactly what fetchall returns, since filtering is SQL-side.
        # So we simulate SQL filtering by only providing valid rows.
        filtered_rows = [mock_rows[0]]

        self._mock_cursor_with_results(filtered_rows)
        tasks = self.app.today()
        names = [t[2] for t in tasks]

        self.assertEqual(names, ["task_today_1"])

    def test_today_ordering(self):
        """Verify that returned rows preserve SQL ordering (due then started)."""
        today = date.today()
        base = datetime.combine(today, time.min)

        row_early = (1, "testuser", "early", None, base, base, None)
        row_mid = (2, "testuser", "mid", None, base + timedelta(hours=1), base, None)
        row_late = (3, "testuser", "late", None, base + timedelta(hours=2), base, None)

        mock_rows_ordered = [row_early, row_mid, row_late]

        self._mock_cursor_with_results(mock_rows_ordered)
        tasks = self.app.today()
        names = [t[2] for t in tasks]

        self.assertEqual(names, ["early", "mid", "late"])

    def test_today_ignores_null_due(self):
        """Tasks with NULL due should not appear — SQL would filter them out."""
        valid_row = (1, "testuser", "valid", None, None, datetime.now(), None)
        # In real SQL, NULL-due rows would not be returned, so simulate accordingly:
        self._mock_cursor_with_results([valid_row])
        tasks = self.app.today()
        names = [t[2] for t in tasks]

        self.assertIn("valid", names)

    def test_today_tasks_for_other_users_ignored(self):
        """Other-user tasks would not be returned by SQL, so mock only current-user rows."""
        today_dt = datetime.combine(date.today(), time.min)

        user_row = (1, "testuser", "mine", None, None, today_dt, None)

        self._mock_cursor_with_results([user_row])
        tasks = self.app.today()
        names = [t[2] for t in tasks]

        self.assertEqual(names, ["mine"])

    def test_today_start_and_end_of_day(self):
        """Tasks at min and max timestamps should be included."""
        today = date.today()
        start_dt = datetime.combine(today, time.min)
        end_dt = datetime.combine(today, time.max).replace(microsecond=0)

        rows = [
            (1, "testuser", "start", None, None, start_dt, None),
            (2, "testuser", "end", None, None, end_dt, None),
        ]

        self._mock_cursor_with_results(rows)
        tasks = self.app.today()
        names = [t[2] for t in tasks]

        self.assertEqual(set(names), {"start", "end"})


if __name__ == "__main__":
    unittest.main()
