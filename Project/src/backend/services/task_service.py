from collections import defaultdict
from datetime import date, timedelta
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
        overdue = sum(1 for t in tasks if t.days_left < 0 and not t.completed)
        
        # Panic meter: considers both overdue and due soon tasks
        # Overdue tasks count double towards panic level
        if open_tasks > 0:
            panic_score = (overdue * 2 + due_soon) / open_tasks
            panic_ratio = min(panic_score, 1.0)  # Cap at 100%
        else:
            panic_ratio = 0.0
            
        if panic_ratio < 0.25:
            color = "green"
            message = "Chill, you're ahead 😎"
        elif panic_ratio < 0.5:
            color = "yellow"
            message = "Might wanna grab some Celsius ⚡"
        else:
            color = "red"
            message = "You're cooked gng 🥀"
        
        return {
            "tasks": [t.to_dict() for t in tasks],
            "progress_percent": round((completed / total) * 100, 2) if total else 0.0,
            "panic_meter": {"value": round(panic_ratio, 2), "color": color, "message": message},
            "total_tasks": total,
            "open_tasks": open_tasks,
            "completed_tasks": completed,
            "overdue": overdue,
            "due_soon": due_soon,
        }

    @staticmethod
    def get_study_recommendations(tasks: List[Task]) -> List[dict]:
        """Generate smart study recommendations based on task analysis"""
        recommendations = []
        today = date.today()
        
        # Get open tasks
        open_tasks = [t for t in tasks if not t.completed]
        overdue = [t for t in open_tasks if t.days_left < 0]
        due_today = [t for t in open_tasks if t.days_left == 0]
        due_tomorrow = [t for t in open_tasks if t.days_left == 1]
        due_this_week = [t for t in open_tasks if 0 < t.days_left <= 7]
        
        # Priority 1: Overdue tasks
        if overdue:
            worst = min(overdue, key=lambda t: t.days_left)
            recommendations.append({
                "priority": "critical",
                "icon": "🚨",
                "title": "Overdue Alert",
                "message": f"'{worst.title}' is {abs(worst.days_left)} days overdue! Focus on this first.",
                "action": "Start now"
            })
        
        # Priority 2: Due today
        if due_today:
            recommendations.append({
                "priority": "high",
                "icon": "⏰",
                "title": "Due Today",
                "message": f"You have {len(due_today)} task(s) due today. Time to lock in!",
                "action": "Get it done"
            })
        
        # Priority 3: Due tomorrow
        if due_tomorrow:
            recommendations.append({
                "priority": "medium",
                "icon": "📅",
                "title": "Tomorrow's Load",
                "message": f"{len(due_tomorrow)} task(s) due tomorrow. Start early to avoid the crunch.",
                "action": "Plan ahead"
            })
        
        # Priority 4: Heavy week ahead
        if len(due_this_week) >= 5:
            recommendations.append({
                "priority": "medium",
                "icon": "📚",
                "title": "Busy Week Ahead",
                "message": f"{len(due_this_week)} tasks due this week. Consider breaking them into smaller chunks.",
                "action": "Spread it out"
            })
        
        # Check for exam/high-difficulty tasks
        high_priority = [t for t in open_tasks if t.difficulty == "High" and t.days_left <= 7]
        if high_priority:
            task = high_priority[0]
            recommendations.append({
                "priority": "high",
                "icon": "🎯",
                "title": "High-Stakes Task",
                "message": f"'{task.title}' looks intense. Block out dedicated study time.",
                "action": "Deep focus"
            })
        
        # Course balance check
        course_counts = defaultdict(int)
        for t in open_tasks:
            course_counts[t.course] += 1
        if course_counts:
            heaviest_course = max(course_counts.items(), key=lambda x: x[1])
            if heaviest_course[1] >= 3:
                recommendations.append({
                    "priority": "low",
                    "icon": "⚖️",
                    "title": "Course Overload",
                    "message": f"{heaviest_course[0]} has {heaviest_course[1]} pending tasks. Don't neglect other courses!",
                    "action": "Balance workload"
                })
        
        # Positive reinforcement
        if not overdue and not due_today and len(open_tasks) <= 3:
            recommendations.append({
                "priority": "low",
                "icon": "✨",
                "title": "Looking Good!",
                "message": "You're on top of things! Great job staying ahead.",
                "action": "Keep it up"
            })
        
        # No tasks scenario
        if not open_tasks:
            recommendations.append({
                "priority": "low",
                "icon": "🎉",
                "title": "All Clear!",
                "message": "No pending tasks! Time to relax or get ahead on future work.",
                "action": "You earned it"
            })
        
        return recommendations[:4]  # Return top 4 recommendations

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
