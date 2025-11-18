from datetime import date, timedelta

class TaskService:
    @staticmethod
    def progress(tasks):
        if not tasks:
            return 0
        return round(sum(t.completed for t in tasks) / len(tasks) * 100, 2)

    @staticmethod
    def panic(tasks):
        if not tasks:
            return {"value": 0, "color": "green"}

        due_soon = sum(1 for t in tasks if t.is_due_soon and not t.completed)
        ratio = round(due_soon / len(tasks), 2)
        color = "green" if ratio < 0.33 else "yellow" if ratio < 0.66 else "red"
        return {"value": ratio, "color": color}

    @staticmethod
    def upcoming(tasks, limit=3):
        return [t for t in tasks if t.days_left >= 0][:limit]
