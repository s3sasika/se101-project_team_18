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


class TestTomorrowFunction(unittest.TestCase):
    """Test cases for the tomorrow() function."""

    def setUp(self):
        """Set up test fixtures before each test method."""
        self.app = ToDoApp.__new__(ToDoApp)  # Create instance without calling __init__
        self.app.conn = MagicMock()
        self.app.userid = "testuser"

    def tearDown(self):
        """Clean up after each test method."""
        self.app = None

    def test_tomorrow_returns_empty_list_when_no_connection(self):
        """Test that tomorrow() returns empty list when there's no database connection."""
        self.app.conn = None
        result = self.app.tomorrow()
        self.assertEqual(result, [])

    def test_tomorrow_returns_empty_list_when_no_userid(self):
        """Test that tomorrow() returns empty list when userid is not set."""
        self.app.userid = None
        result = self.app.tomorrow()
        self.assertEqual(result, [])

    @patch('code.datetime')
    def test_tomorrow_retrieves_tasks_due_tomorrow(self, mock_datetime):
        """Test that tomorrow() retrieves tasks due tomorrow."""
        # Mock the current time
        mock_now = datetime(2025, 11, 10, 14, 30, 0)
        mock_datetime.now.return_value = mock_now
        mock_datetime.combine = datetime.combine
        mock_datetime.min = datetime.min
        
        # Expected tomorrow date
        tomorrow_date = mock_now.date() + timedelta(days=1)
        tomorrow_start = datetime.combine(tomorrow_date, datetime.min.time())
        
        # Mock cursor
        mock_cursor = MagicMock()
        mock_tasks = [
            {
                'id': 1,
                'userid': 'testuser',
                'item': 'Task 1',
                'type': 'work',
                'started': tomorrow_start,
                'due': tomorrow_start + timedelta(hours=10),
                'done': None
            },
            {
                'id': 2,
                'userid': 'testuser',
                'item': 'Task 2',
                'type': 'personal',
                'started': tomorrow_start,
                'due': tomorrow_start + timedelta(hours=15),
                'done': None
            }
        ]
        mock_cursor.fetchall.return_value = mock_tasks
        self.app.conn.cursor.return_value = mock_cursor
        
        result = self.app.tomorrow()
        
        # Verify the query was executed
        mock_cursor.execute.assert_called_once()
        # Verify cursor was closed
        mock_cursor.close.assert_called_once()
        # Verify results
        self.assertEqual(len(result), 2)
        self.assertEqual(result, mock_tasks)

    @patch('code.datetime')
    def test_tomorrow_filters_by_userid(self, mock_datetime):
        """Test that tomorrow() only retrieves tasks for the current user."""
        # Mock the current time
        mock_now = datetime(2025, 11, 10, 14, 30, 0)
        mock_datetime.now.return_value = mock_now
        mock_datetime.combine = datetime.combine
        mock_datetime.min = datetime.min
        
        # Mock cursor
        mock_cursor = MagicMock()
        mock_cursor.fetchall.return_value = []
        self.app.conn.cursor.return_value = mock_cursor
        
        self.app.userid = "specificuser"
        self.app.tomorrow()
        
        # Check that userid was passed in the query
        call_args = mock_cursor.execute.call_args
        self.assertEqual(call_args[0][1][0], "specificuser")

    @patch('code.datetime')
    def test_tomorrow_returns_empty_list_when_no_tasks(self, mock_datetime):
        """Test that tomorrow() returns empty list when no tasks are due tomorrow."""
        # Mock the current time
        mock_now = datetime(2025, 11, 10, 14, 30, 0)
        mock_datetime.now.return_value = mock_now
        mock_datetime.combine = datetime.combine
        mock_datetime.min = datetime.min
        
        # Mock cursor with no results
        mock_cursor = MagicMock()
        mock_cursor.fetchall.return_value = []
        self.app.conn.cursor.return_value = mock_cursor
        
        result = self.app.tomorrow()
        
        self.assertEqual(result, [])

    @patch('code.datetime')
    def test_tomorrow_handles_database_error(self, mock_datetime):
        """Test that tomorrow() returns empty list on database error."""
        # Mock the current time
        mock_now = datetime(2025, 11, 10, 14, 30, 0)
        mock_datetime.now.return_value = mock_now
        mock_datetime.combine = datetime.combine
        mock_datetime.min = datetime.min
        
        # Mock cursor that raises an error
        mock_cursor = MagicMock()
        import pymysql
        mock_cursor.execute.side_effect = pymysql.Error("Database error")
        self.app.conn.cursor.return_value = mock_cursor
        
        result = self.app.tomorrow()
        
        self.assertEqual(result, [])
        # Verify cursor was still closed
        mock_cursor.close.assert_called_once()

    @patch('code.datetime')
    def test_tomorrow_orders_by_due_then_started(self, mock_datetime):
        """Test that tomorrow() returns tasks ordered by due date, then started date."""
        # Mock the current time
        mock_now = datetime(2025, 11, 10, 14, 30, 0)
        mock_datetime.now.return_value = mock_now
        mock_datetime.combine = datetime.combine
        mock_datetime.min = datetime.min
        
        tomorrow_date = mock_now.date() + timedelta(days=1)
        tomorrow_start = datetime.combine(tomorrow_date, datetime.min.time())
        
        # Mock cursor with ordered results
        mock_cursor = MagicMock()
        mock_tasks = [
            {
                'id': 1,
                'userid': 'testuser',
                'item': 'Early task',
                'type': 'work',
                'started': tomorrow_start,
                'due': tomorrow_start + timedelta(hours=8),
                'done': None
            },
            {
                'id': 2,
                'userid': 'testuser',
                'item': 'Late task',
                'type': 'personal',
                'started': tomorrow_start + timedelta(hours=2),
                'due': tomorrow_start + timedelta(hours=18),
                'done': None
            }
        ]
        mock_cursor.fetchall.return_value = mock_tasks
        self.app.conn.cursor.return_value = mock_cursor
        
        result = self.app.tomorrow()
        
        # Verify ORDER BY clause was used in query
        query = mock_cursor.execute.call_args[0][0]
        self.assertIn("ORDER BY due ASC, started ASC", query)
        self.assertEqual(result[0]['item'], 'Early task')
        self.assertEqual(result[1]['item'], 'Late task')

    @patch('code.datetime')
    def test_tomorrow_excludes_completed_tasks(self, mock_datetime):
        """Test that tomorrow() excludes tasks already completed before tomorrow."""
        # Mock the current time
        mock_now = datetime(2025, 11, 10, 14, 30, 0)
        mock_datetime.now.return_value = mock_now
        mock_datetime.combine = datetime.combine
        mock_datetime.min = datetime.min
        
        tomorrow_date = mock_now.date() + timedelta(days=1)
        tomorrow_start = datetime.combine(tomorrow_date, datetime.min.time())
        
        # Mock cursor with only incomplete tasks
        mock_cursor = MagicMock()
        mock_tasks = [
            {
                'id': 1,
                'userid': 'testuser',
                'item': 'Incomplete task',
                'type': 'work',
                'started': tomorrow_start,
                'due': tomorrow_start + timedelta(hours=10),
                'done': None  # Not completed
            }
        ]
        mock_cursor.fetchall.return_value = mock_tasks
        self.app.conn.cursor.return_value = mock_cursor
        
        result = self.app.tomorrow()
        
        # Verify query checks for incomplete tasks
        query = mock_cursor.execute.call_args[0][0]
        self.assertIn("done IS NULL OR done >", query)
        self.assertEqual(len(result), 1)


if __name__ == '__main__':
    unittest.main()
