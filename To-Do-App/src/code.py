#!/usr/bin/env python3

import pymysql
from getpass import getpass
import argparse
from datetime import datetime, timedelta

# assuming this is constant
DB_HOST = "riku.shoshin.uwaterloo.ca"
DB_NAME = "SE101_Team_18"

# database schema (table is already created):
"""
CREATE TABLE ToDoData (
    id INT AUTO_INCREMENT PRIMARY KEY,
    userid INT NOT NULL,
    item VARCHAR(255),
    type VARCHAR(255),
    started DATETIME,
    due DATETIME,
    done DATETIME
);
"""

# to-do app
class ToDoApp:
    def __init__(self,username=None, password=None):
        print("Initializing ToDoApp")
        self.conn = None
        self.userid = username
        self.connect(username, password)

    def connect(self, username=None, password=None):
        """Establish a connection to the MySQL database."""
        print("connect() called with username=%s", username)
        if username is None:
            username = getpass("Enter MySQL username: ")
        if password is None:
            password = getpass(f"Enter MySQL password for user '{username}': ")
        try:
            self.conn = pymysql.connect(
                host=DB_HOST,
                user=username,
                password=password,
                database=DB_NAME,
            )
            print("Successfully connected to MySQL database '%s' as user '%s'", DB_NAME, username)
        except pymysql.Error as e:
            print("Database connection failed: %s", e)
            self.conn = None

    def disconnect(self):
        """Close the database connection cleanly."""
        print("disconnect() called")
        if self.conn:
            self.conn.close()
            self.conn = None
            print("Database connection closed successfully")
        else:
            print("disconnect() called but no active connection was found")

    def add(self, item, type_=None, started=None, due=None, done=None):
        """Add a new task to the ToDoData table."""
        # TODO; implementation
        pass

    def update(self, item, type_=None, started=None, due=None, done=None):
        """Update existing task fields for a given item."""
        # TODO; implementation
        pass

    def delete(self):
        # TODO; implementation
        pass

    def next(self):
        """
        Retrieve the next pending task, ordered by due date ascending, then started date ascending.
        If no tasks are pending, return None.
        """
        if not self.conn:
            print("next() called without an active DB connection")
            return None
        if not self.userid:
            print("next() called but userid is not set")
            return None

        query = """
            SELECT id, userid, item, type, started, due, done
            FROM ToDoData
            WHERE userid = %s
              AND done IS NULL
            ORDER BY due ASC, started ASC
            LIMIT 1
        """

        cursor = self.conn.cursor(pymysql.cursors.DictCursor)
        try:
            cursor.execute(query, (self.userid,))
            row = cursor.fetchone()
            if row:
                print("next() retrieved task '%s' for userid '%s'", row['item'], self.userid)
            else:
                print("next() found no pending tasks for userid '%s'", self.userid)
            return row
        except pymysql.Error as e:
            print("next() query failed: %s", e)
            return None
        finally:
            cursor.close()

    def today(self):
        # TODO; implementation
        pass

    def tomorrow(self):
        """
        Retrieve all tasks for the logged-in user that are due tomorrow.
        Returns an ordered list (due ASC, started ASC). Returns [] if none found or on error.
        """
        if not self.conn:
            print("tomorrow() called without an active DB connection")
            return []
        if not self.userid:
            print("tomorrow() called but userid is not set")
            return []

        # Calculate the datetime window for "tomorrow"
        tomorrow_date = datetime.now().date() + timedelta(days=1)
        tomorrow_start = datetime.combine(tomorrow_date, datetime.min.time())
        tomorrow_end = tomorrow_start + timedelta(days=1)

        query = """
            SELECT id, userid, item, type, started, due, done
            FROM ToDoData
            WHERE userid = %s
              AND due >= %s AND due < %s
              AND (done IS NULL OR done > %s)
            ORDER BY due ASC, started ASC
        """

        cursor = self.conn.cursor(pymysql.cursors.DictCursor)
        try:
            cursor.execute(query, (self.userid, tomorrow_start, tomorrow_end, tomorrow_start))
            rows = cursor.fetchall()
            print("tomorrow() retrieved %d task(s) due tomorrow for userid '%s'", len(rows), self.userid)
            return rows
        except pymysql.Error as e:
            print("tomorrow() query failed: %s", e)
            return []
        finally:
            cursor.close()


# cli entry point
def parse_args():
    parser = argparse.ArgumentParser(description="To-Do Application MySQL Setup")
    parser.add_argument('-p', '--password', help='MySQL password (optional, will prompt if missing)')
    parser.add_argument('-u', '--username', help='MySQL username')
    return parser.parse_args()

def main():
    args = parse_args()
    print("Starting ToDoApp main()")

    app = ToDoApp(username=args.username, password=args.password)
    if not app.conn:
        print("Application could not establish database connection")

    # Example usage for manual testing:
    # app.add("Buy groceries", type_="personal")
    # next_task = app.next()

    app.disconnect()
    print("ToDoApp exited cleanly")

if __name__ == "__main__":
    main()
