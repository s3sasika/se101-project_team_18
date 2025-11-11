#!/usr/bin/env python3
import unittest
from unittest.mock import MagicMock, patch
import sys, os

# Ensure src path is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))
from code import ToDoApp

class TestDeleteFunction(unittest.TestCase):
    def setUp(self):
        self.app = ToDoApp.__new__(ToDoApp)
        self.app.conn = MagicMock()
        self.app.userid = "testuser"

    def test_delete_no_connection(self):
        self.app.conn = None
        with patch('builtins.print') as mock_print:
            result = self.app.delete('Task1')
            self.assertFalse(result)
            mock_print.assert_any_call("delete() called without an active DB connection")

    def test_delete_no_userid(self):
        self.app.userid = None
        with patch('builtins.print') as mock_print:
            result = self.app.delete('Task1')
            self.assertFalse(result)
            mock_print.assert_any_call("delete() called but userid is not set")

    def test_delete_not_found(self):
        # Simulate SELECT returning no row
        mock_cursor = MagicMock()
        mock_cursor.fetchone.return_value = None
        self.app.conn.cursor.return_value = mock_cursor
        with patch('builtins.print') as mock_print:
            result = self.app.delete('MissingTask')
            self.assertFalse(result)
            mock_print.assert_any_call("delete() found no task named 'MissingTask' for userid 'testuser'")
        mock_cursor.close.assert_called_once()

    def test_delete_success(self):
        # Simulate task found then deleted
        mock_cursor = MagicMock()
        # first fetchone() for existence returns non-None
        mock_cursor.fetchone.side_effect = [{"id": 123}, None]  # Only first used; second ignored
        self.app.conn.cursor.return_value = mock_cursor
        with patch('builtins.print') as mock_print:
            result = self.app.delete('Task1')
            self.assertTrue(result)
            mock_print.assert_any_call("delete() successfully deleted task 'Task1' for userid 'testuser'")
        mock_cursor.execute.assert_any_call("SELECT id FROM ToDoData WHERE userid = %s AND item = %s", ("testuser", "Task1"))
        mock_cursor.execute.assert_any_call("DELETE FROM ToDoData WHERE userid = %s AND item = %s", ("testuser", "Task1"))
        mock_cursor.close.assert_called_once()
        self.app.conn.commit.assert_called_once()

    def test_delete_db_error(self):
        mock_cursor = MagicMock()
        import pymysql
        mock_cursor.execute.side_effect = pymysql.Error("DB error")
        self.app.conn.cursor.return_value = mock_cursor
        with patch('builtins.print') as mock_print:
            result = self.app.delete('Task1')
            self.assertFalse(result)
            self.assertTrue(any("delete() query failed:" in str(call) for call in mock_print.call_args_list))
        mock_cursor.close.assert_called_once()

if __name__ == '__main__':
    unittest.main()
