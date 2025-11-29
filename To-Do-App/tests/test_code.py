#!/usr/bin/env python3

import unittest
from unittest.mock import MagicMock, patch
from datetime import datetime, timedelta
import sys
import os

try:
    import pymysql
except ModuleNotFoundError:
    pymysql = MagicMock(name="pymysql")

    class DummyMySQLError(Exception):
        pass

    pymysql.Error = DummyMySQLError
    pymysql.cursors = type('Cursors', (), {'DictCursor': object()})
    pymysql.connect = MagicMock(name="pymysql.connect")
    sys.modules['pymysql'] = pymysql

# Add parent directory to path to import code module
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))
from code import ToDoApp


class TestNextFunction(unittest.TestCase):
    """Test cases for the next() function."""

    def setUp(self):
        self.app = ToDoApp.__new__(ToDoApp)
        self.app.conn = MagicMock()
        self.app.userid = "testuser"

    def tearDown(self):
        self.app = None

    def test_next_returns_none_without_connection(self):
        self.app.conn = None
        result = self.app.next()
        self.assertIsNone(result)

    def test_next_returns_none_without_userid(self):
        self.app.userid = None
        result = self.app.next()
        self.assertIsNone(result)

    def test_next_returns_next_task(self):
        mock_cursor = MagicMock()
        task = {
            'id': 1,
            'userid': 'testuser',
            'item': 'Pending task',
            'type': 'work',
            'started': datetime(2025, 1, 1, 9, 0, 0),
            'due': datetime(2025, 1, 1, 17, 0, 0),
            'done': None,
        }
        mock_cursor.fetchone.return_value = task
        self.app.conn.cursor.return_value = mock_cursor

        result = self.app.next()

        self.app.conn.cursor.assert_called_once_with(pymysql.cursors.DictCursor)
        mock_cursor.execute.assert_called_once()
        query, params = mock_cursor.execute.call_args[0]
        self.assertIn("done IS NULL", query)
        self.assertIn("ORDER BY due ASC, started ASC", query)
        self.assertEqual(params[0], "testuser")
        mock_cursor.close.assert_called_once()
        self.assertEqual(result, task)

    def test_next_returns_none_when_no_tasks(self):
        mock_cursor = MagicMock()
        mock_cursor.fetchone.return_value = None
        self.app.conn.cursor.return_value = mock_cursor

        result = self.app.next()

        self.assertIsNone(result)
        mock_cursor.execute.assert_called_once()
        mock_cursor.close.assert_called_once()

    def test_next_handles_database_error(self):
        mock_cursor = MagicMock()
        mock_cursor.execute.side_effect = pymysql.Error("Database failure")
        self.app.conn.cursor.return_value = mock_cursor

        result = self.app.next()

        self.assertIsNone(result)
        mock_cursor.close.assert_called_once()


if __name__ == '__main__':
    unittest.main()
