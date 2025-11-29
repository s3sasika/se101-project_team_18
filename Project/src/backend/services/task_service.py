from collections import defaultdict
from datetime import date
from typing import Callable, Dict, List
from ..models.task import Task
from calendar import month_name

class TaskService:

    @staticmethod
    def dashboard_payload(tasks: List[Task]) -> dict:
        total = len(tasks)
        completed = sum(1 for t in tasks if t.completed)
        open_tasks = total - completed
        due_soon = sum(1 for t in tasks if t.is_due_soon and not t.completed)
        # panic meter stuff
        panic_ratio = round(due_soon / total, 2) if total else 0.0
        if panic_ratio < 0.33:
            color = "green"
        elif panic_ratio < 0.66:
            color = "yellow"
        else:
            color = "red"
        return {
            "tasks": [t.to_dict() for t in tasks],
            "progress_percent": round((completed / total) * 100, 2) if total else 0.0,
            "panic_meter": {"value": panic_ratio, "color": color},
            "total_tasks": total,
            "open_tasks": open_tasks,
            "completed_tasks": completed,
        }

    @staticmethod
    def upcoming_tasks(tasks: List[Task], limit: int = 3) -> List[dict]:
        pending = [t for t in tasks if not t.completed and t.days_left >= 0]
        return [t.to_dict() for t in sorted(pending, key=lambda x: x.due_date)[:limit]]

    @staticmethod
    def upcoming(tasks: List[Task], limit: int = 3) -> List[Task]:
        """Return upcoming Task objects (not dicts) for routes that need them."""
        pending = [t for t in tasks if not t.completed and t.days_left >= 0]
        return sorted(pending, key=lambda x: x.due_date)[:limit]

    @staticmethod
    def tasks_for_date(tasks: List[Task], target_date: date, label: str):
        filtered = [t.to_dict() for t in tasks if t.due_date == target_date]
        return {"label": label, "date": target_date.isoformat(), "tasks": filtered}

    @staticmethod
    def aggregate_by(tasks: List[Task], accessor: Callable[[Task], str]) -> List[dict]:
        counts = defaultdict(int)
        for t in tasks:
            counts[accessor(t)] += 1
        total = sum(counts.values()) or 1
        return [{"label": k, "value": v, "percent": round((v / total) * 100, 1)} for k, v in sorted(counts.items())]

    @staticmethod
    def aggregate_by_status(tasks: List[Task]):
        return TaskService.aggregate_by(tasks, lambda t: "Complete" if t.completed else ("Overdue" if t.days_left < 0 else "Open"))

    @staticmethod
    def aggregate_by_type(tasks: List[Task]):
        return TaskService.aggregate_by(tasks, lambda t: t.task_type.title())

    @staticmethod
    def aggregate_by_course(tasks: List[Task]):
        return TaskService.aggregate_by(tasks, lambda t: t.course)

    @staticmethod
    def aggregate_by_difficulty(tasks: List[Task]):
        return TaskService.aggregate_by(tasks, lambda t: t.difficulty)

    @staticmethod
    def course_breakdown(tasks: List[Task]) -> List[Dict]:
        stats = defaultdict(lambda: {"total": 0, "completed": 0})
        for t in tasks:
            stats[t.course]["total"] += 1
            stats[t.course]["completed"] += int(t.completed)
        breakdown = []
        for course, data in sorted(stats.items()):
            total, completed = data["total"], data["completed"]
            breakdown.append({
                "course": course,
                "total": total,
                "completed": completed,
                "open": total - completed,
                "percent": round((completed / total) * 100, 1) if total else 0.0,
            })
        return breakdown

    @staticmethod
    def monthly_report(tasks: List[Task]) -> List[Dict]:
        buckets = defaultdict(list)
        for t in tasks:
            month_anchor = t.due_date.replace(day=1)
            buckets[month_anchor].append(t)
        report = []
        for month_anchor in sorted(buckets.keys()):
            month_tasks = buckets[month_anchor]
            total = len(month_tasks)
            completed = sum(1 for t in month_tasks if t.completed)
            overdue = sum(1 for t in month_tasks if not t.completed and t.days_left < 0)
            report.append({
                "label": f"{month_name[month_anchor.month]} {month_anchor.year}",
                "year": month_anchor.year,
                "month": month_anchor.month,
                "total": total,
                "completed": completed,
                "open": total - completed,
                "overdue": overdue,
                "tasks": [t.to_dict() for t in month_tasks],
            })
        return report
