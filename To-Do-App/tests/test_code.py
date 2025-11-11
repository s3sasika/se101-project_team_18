#!/usr/bin/env python3

import unittest
from unittest.mock import MagicMock, patch
from datetime import datetime
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))
from code import ToDoApp

class TestUpdateFunction(unittest.TestCase):
    def setUp(self):
        self.app = ToDoApp.__new__(ToDoApp)
        self.app.conn = MagicMock()
        self.app.userid = "testuser"

    def test_update_no_connection(self):
        self.app.conn = None
        with patch('builtins.print') as mock_print:
            self.app.update(item="Task1", type_="work")
            mock_print.assert_any_call("Update operation failed: no active database connection")

    def test_update_no_userid(self):
        self.app.userid = None
        with patch('builtins.print') as mock_print:
            self.app.update(item="Task1", type_="work")
            mock_print.assert_any_call("Update operation failed: userid is not set")

    def test_update_no_id_or_item(self):
        with patch('builtins.print') as mock_print:
            self.app.update(type_="work")
            mock_print.assert_any_call("Update failed: must specify id or item")

    def test_update_nothing_to_update(self):
        with patch('builtins.print') as mock_print:
            self.app.update(item="Task1")
            mock_print.assert_any_call("Update operation skipped: no fields to update")

    def test_update_success_by_item(self):
        mock_cursor = MagicMock()
        mock_cursor.execute.return_value = 1
        self.app.conn.cursor.return_value.__enter__.return_value = mock_cursor
        with patch('builtins.print') as mock_print:
            self.app.update(item="Task1", type_="work")
            mock_print.assert_any_call("Task 'Task1' updated successfully")

    def test_update_success_by_id(self):
        mock_cursor = MagicMock()
        mock_cursor.execute.return_value = 1
        self.app.conn.cursor.return_value.__enter__.return_value = mock_cursor
        with patch('builtins.print') as mock_print:
            self.app.update(item=42, type_="work")
            mock_print.assert_any_call("Task '42' updated successfully")

    def test_update_no_matching_record(self):
        mock_cursor = MagicMock()
        mock_cursor.execute.return_value = 0
        self.app.conn.cursor.return_value.__enter__.return_value = mock_cursor
        with patch('builtins.print') as mock_print:
            self.app.update(item="Task1", type_="work")
            mock_print.assert_any_call("No matching record found to update for item 'Task1'")

    def test_update_database_error(self):
        mock_cursor = MagicMock()
        import pymysql
        mock_cursor.execute.side_effect = pymysql.Error("DB error")
        self.app.conn.cursor.return_value.__enter__.return_value = mock_cursor
        with patch('builtins.print') as mock_print:
            self.app.update(item="Task1", type_="work")
            self.assertTrue(any("Error updating task item='Task1':" in str(call) for call in mock_print.call_args_list))

if __name__ == '__main__':
    unittest.main()
