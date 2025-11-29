from dataclasses import dataclass, asdict
from datetime import datetime, date
from ..config import DATE_FMT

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
    # Handle due date - could be datetime object or string
    due = row["due"]
    if isinstance(due, str):
        due_date = datetime.strptime(due, DATE_FMT).date()
    elif isinstance(due, datetime):
        due_date = due.date()
    else:
        due_date = due  # Already a date object
    
    return Task(
        task_id=row["id"],
        user_id=row["userid"],
        item=row["item"],
        task_type=row["type"],
        due_date=due_date,
        completed=bool(row["done"]),
    )
