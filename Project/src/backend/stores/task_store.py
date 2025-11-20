from database import db
from models.task import row_to_task
from src.backend.config import DATE_FMT
from datetime import datetime

class TaskStore:

    @staticmethod
    def fetch_all(user_id):
        with db.cursor() as cur:
            cur.execute("""
                SELECT * FROM ToDoData
                WHERE userid = %s
                ORDER BY due ASC
            """, (user_id,))
            rows = cur.fetchall()
        return [row_to_task(r) for r in rows]

    @staticmethod
    def get(task_id, user_id):
        with db.cursor() as cur:
            cur.execute("""
                SELECT * FROM ToDoData
                WHERE id=%s AND userid=%s
            """, (task_id, user_id))
            row = cur.fetchone()
        return row_to_task(row) if row else None

    @staticmethod
    def create(user_id, payload):
        with db.cursor() as cur:
            cur.execute("""
                INSERT INTO ToDoData (userid, item, type, started, due, done)
                VALUES (%s, %s, %s, NOW(), %s, %s)
            """, (
                user_id,
                payload["item"],
                payload["task_type"],
                payload["due_date"],
                1 if payload.get("completed") else 0,
            ))
            task_id = cur.lastrowid
        return TaskStore.get(task_id, user_id)

    @staticmethod
    def update(task_id, user_id, payload):
        fields, values = [], []

        for col in ("item", "task_type"):
            if col in payload:
                fields.append(f"{'type' if col=='task_type' else col}=%s")
                values.append(payload[col])

        if "due_date" in payload:
            fields.append("due=%s")
            values.append(payload["due_date"])

        if "completed" in payload:
            fields.append("done=%s")
            values.append(int(payload["completed"]))

        if not fields:
            return None

        values.extend([task_id, user_id])

        with db.cursor() as cur:
            cur.execute(
                f"UPDATE ToDoData SET {', '.join(fields)} WHERE id=%s AND userid=%s",
                values,
            )

        return TaskStore.get(task_id, user_id)

    @staticmethod
    def delete(task_id, user_id):
        with db.cursor() as cur:
            cur.execute("DELETE FROM ToDoData WHERE id=%s AND userid=%s",
                        (task_id, user_id))
            return cur.rowcount > 0
