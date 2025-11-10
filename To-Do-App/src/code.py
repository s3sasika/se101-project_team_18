#!/usr/bin/env python3

import pymysql
from getpass import getpass
import argparse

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
        # TODO; implementation
        pass

    def today(self):
        """
        Return all pending tasks for the current user that are due today.

        Returns:
            list[tuple]: Query results ordered by due date then start date.
        Raises:
            RuntimeError: If the database connection or userid is not set.
        """
        if not self.conn:
            raise RuntimeError("Database connection is not established. Call connect() first.")

        if not self.userid:
            raise RuntimeError("User ID is not set. Initialize ToDoApp with a username.")

        query = (
            "SELECT id, userid, item, type, started, due, done "
            "FROM ToDoData "
            "WHERE userid = %s "
            "AND DATE(due) = CURDATE() "
            "AND done IS NULL "
            "ORDER BY due ASC, started ASC"
        )

        with self.conn.cursor() as cursor:
            cursor.execute(query, (self.userid,))
            tasks_due_today = cursor.fetchall()

        return tasks_due_today

    def tomorrow(self):
        # TODO; implementation
        pass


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
