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
        print("add() called with userid=%s, item=%s, type=%s, started=%s, due=%s, done=%s" % (self.userid, item, type_, started, due, done))
        if not self.conn:
            print("Add operation failed: no active database connection")
            return
        if not self.userid:
            print("Add operation failed: userid is not set")
            return
            
        try:
            with self.conn.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO ToDoData (userid, item, type, started, due, done)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    """,
                    (self.userid, item, type_, started, due, done)
                )
            self.conn.commit()
            print("Task '%s' added successfully" % item)
        except pymysql.Error as e:
            print("Error adding task '%s': %s" % (item, e))


    def update(self, id=None, item=None, type_=None, started=None, due=None, done=None):
        """Update task fields by id (preferred) or item."""
        print(f"update() called with userid={self.userid}, id={id}, item={item}, type={type_}, started={started}, due={due}, done={done}")

        if not self.conn:
            print("Update failed: no active database connection")
            return
        if not self.userid:
            print("Update failed: userid not set")
            return
        if not (id or item):
            print("Update failed: must specify id or item")
            return

        # Build update fields
        fields = {"item": item, "type": type_, "started": started, "due": due, "done": done}
        updates = []
        values = []
        for k, v in fields.items():
            if v is not None:
                updates.append(f"{k}=%s")
                values.append(v)

        if not updates:
            print("Nothing to update")
            return

        # Determine which column to use for WHERE
        cond_field = "id" if id else "item"
        cond_val = id if id else item

        query = f"UPDATE ToDoData SET {', '.join(updates)} WHERE {cond_field}=%s AND userid=%s"
        values.append(cond_val)
        values.append(self.userid)

        try:
            with self.conn.cursor() as cursor:
                rows = cursor.execute(query, values)
            self.conn.commit()
            if rows > 0:
                print(f"Task {cond_field}='{cond_val}' updated successfully")
            else:
                print(f"No matching record found to update for item {cond_field}='{cond_val}'")
        except pymysql.Error as e:
            print(f"Error updating task {cond_field}='{cond_val}': {e}")

    def delete(self, item):
        """
        Delete a task for the current user by its item name.
        Returns True if deleted, False otherwise.
        """
        if not self.conn:
            print("delete() called without an active DB connection")
            return False
        if not self.userid:
            print("delete() called but userid is not set")
            return False
        cursor = self.conn.cursor()
        try:
        # Check if the task exists for this user
            select_query = "SELECT id FROM ToDoData WHERE userid = %s AND item = %s"
            cursor.execute(select_query, (self.userid, item))
            row = cursor.fetchone()

            if not row:
                print(f"delete() found no task named '{item}' for userid '{self.userid}'")
                return False

        # Perform deletion
            delete_query = "DELETE FROM ToDoData WHERE userid = %s AND item = %s"
            cursor.execute(delete_query, (self.userid, item))
            self.conn.commit()

            print(f"delete() successfully deleted task '{item}' for userid '{self.userid}'")
            return True

        except pymysql.Error as e:
            print(f"delete() query failed: {e}")
            return False
        finally:
            cursor.close()
    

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

        try:
            with self.conn.cursor(pymysql.cursors.DictCursor) as cursor:
                cursor.execute(query, (self.userid, tomorrow_start, tomorrow_end, tomorrow_start))
                rows = cursor.fetchall()
                return rows
        except Exception as e:
            print("tomorrow() query failed:", e)
            return []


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
