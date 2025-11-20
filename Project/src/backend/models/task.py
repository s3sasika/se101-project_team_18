from dataclasses import dataclass, asdict
from datetime import datetime, date
from src.backend.config import DATE_FMT

@dataclass
class Task:
    task_id: int
    user_id: int
    item: str
    task_type: str
    due_date: date
    completed: bool

    @property
    def days_left(self):
        return (self.due_date - date.today()).days

    @property
    def is_due_soon(self):
        return self.days_left <= 3

    def to_dict(self):
        payload = asdict(self)
        payload["due_date"] = self.due_date.isoformat()
        payload["days_left"] = self.days_left
        payload["status"] = (
            "complete" if self.completed else
            "overdue" if self.days_left < 0
            else "open"
        )
        return payload

def row_to_task(row):
    return Task(
        task_id=row["id"],
        user_id=row["userid"],
        item=row["item"],
        task_type=row["type"],
        due_date=datetime.strptime(row["due"], DATE_FMT).date(),
        completed=bool(row["done"]),
    )
