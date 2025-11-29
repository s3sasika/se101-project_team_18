#!/usr/bin/env python3
"""
Seed script to create a test user and sample tasks in the MySQL database.

Test Account Credentials:
    Username: demo
    
Run this script once to populate the database with sample data.
"""

import pymysql
from pymysql.cursors import DictCursor
from datetime import date, datetime, timedelta

# MySQL Database Configuration
DB_HOST = "riku.shoshin.uwaterloo.ca"
DB_NAME = "SE101_Team_18"
DB_USER = "s3sasika"
DB_PASSWORD = "password"

# Test account username
TEST_USERNAME = "demo"


def get_connection():
    """Get a MySQL database connection."""
    return pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        cursorclass=DictCursor,
        autocommit=True
    )


def create_test_user(conn):
    """Create the test user if they don't exist."""
    with conn.cursor() as cursor:
        # Check if user already exists
        cursor.execute("SELECT id FROM Users WHERE username = %s", (TEST_USERNAME,))
        existing = cursor.fetchone()
        
        if existing:
            print(f"✓ Test user '{TEST_USERNAME}' already exists (ID: {existing['id']})")
            return existing['id']
        
        # Create new user
        cursor.execute(
            "INSERT INTO Users (username, created_at) VALUES (%s, NOW())",
            (TEST_USERNAME,)
        )
        user_id = cursor.lastrowid
        print(f"✓ Created test user '{TEST_USERNAME}' (ID: {user_id})")
        return user_id


def seed_sample_tasks(conn, user_id, force=False):
    """Populate the database with sample tasks."""
    today = date.today()
    
    # Sample tasks (course, title, task_type, due_date_offset, completed)
    demo_tasks = [
        ("CS101", "Graph Algorithms Problem Set", "Assignment", 2, False),
        ("MATH204", "Calculus Quiz 4", "Quiz", 1, False),
        ("ENG150", "Reading Reflection: Modern Essays", "Reading", -1, False),
        ("BIO110", "Lab Report: Enzyme Kinetics", "Lab", 7, False),
        ("CS101", "Weekly Coding Lab", "Lab", 0, True),
        ("HIST210", "Research Outline on Industrial Revolution", "Project", 5, False),
        ("PSY201", "Group Presentation Slides", "Presentation", 9, False),
        ("MATH204", "Office Hours Prep", "Prep", 3, True),
        ("CS101", "Midterm Exam", "Exam", 12, False),
        ("STAT330", "Data Analysis Project Milestone", "Project", 15, False),
    ]
    
    # Check if user already has tasks
    with conn.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) as count FROM ToDoData WHERE userid = %s", (user_id,))
        existing_count = cursor.fetchone()['count']
        
        if existing_count > 0 and not force:
            print(f"✓ User already has {existing_count} tasks. Use force=True to add more.")
            return
        
        if force and existing_count > 0:
            # Delete existing tasks first
            cursor.execute("DELETE FROM ToDoData WHERE userid = %s", (user_id,))
            print(f"✓ Deleted {existing_count} existing tasks")
    
    # Insert sample tasks
    with conn.cursor() as cursor:
        for course, title, task_type, day_offset, completed in demo_tasks:
            item = f"{course}: {title}"
            due_date = today + timedelta(days=day_offset)
            # Set started date to before due date to satisfy constraint
            started_date = due_date - timedelta(days=7)  # Started a week before due
            done_date = datetime.now() if completed else None
            
            cursor.execute(
                """
                INSERT INTO ToDoData (userid, item, type, started, due, done)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (user_id, item, task_type, started_date, due_date, done_date)
            )
    
    print(f"✓ Created {len(demo_tasks)} sample tasks for user '{TEST_USERNAME}'")


def main():
    print("=" * 50)
    print("FML Database Seed Script")
    print("=" * 50)
    print(f"\nConnecting to {DB_NAME} on {DB_HOST}...")
    
    try:
        conn = get_connection()
        print("✓ Connected to database\n")
        
        # Create test user
        user_id = create_test_user(conn)
        
        # Seed sample tasks (force=True to reset)
        seed_sample_tasks(conn, user_id, force=True)
        
        conn.close()
        
        print("\n" + "=" * 50)
        print("TEST ACCOUNT CREDENTIALS")
        print("=" * 50)
        print(f"  Username: {TEST_USERNAME}")
        print("=" * 50)
        print("\nYou can now log in with this username!")
        
    except pymysql.Error as e:
        print(f"✗ Database error: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
