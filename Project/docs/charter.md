# Project Charter: Fix My Life

## 1. Project Overview
**FML** is a lightweight productivity web app designed for students to manage academic deadlines with minimal setup. It allows users to track courses, assignments, and exams while visualizing upcoming tasks through a simple dashboard. The app focuses on functionality and clarity.

This project will be built using **Flask** and **mySQL**, running locally. The design emphasizes learning clean backend logic, database interaction, and lightweight UI development.

---

## 2. Purpose and Goals
FML aims to help students manage stress (“FML moments”) by organizing deadlines, tracking progress, and displaying a “panic meter.”  
The key goals are to:
- Provide a **simple, local-first task tracker** for academic use.
- Implement **CRUD** (Create, Read, Update, Delete) operations using Flask + mySQL.
- Display upcoming deadlines and progress visually.
- Keep setup and deployment simple and beginner-friendly.

---

## 3. Scope
### **In Scope**
- Course & assignment tracking with due dates.
- CRUD functions:
  - `add()`
  - `update()`
  - `delete()`
  - `today()`
  - `tomorrow()`
  - `next()`
- Dashboard displaying:
  - Upcoming deadlines and countdowns.
  - Panic meter (🟢🟡🔴) based on due dates.
  - Progress bar (% tasks completed).

### **Out of Scope**
- User authentication or login.
- Cloud hosting or AWS deployment.
- ML features, Rails services, or reminder automation.
- File parsing or real notifications (may simulate warnings like “3 days left”).

---

## 4. Tech Stack

| Component | Technology | Rationale |
|------------|-------------|------------|
| **Backend** | Flask (Python) | Lightweight and ideal for small web apps |
| **Database** | mySQL | No setup required; works locally |
| **Frontend** | HTML + Tailwind CSS + JS | Simple, quick UI with minimal boilerplate |
| **Deployment** | Localhost (optional: Render) | Easy testing and presentation |
| **Version Control** | Git | Branching and merge workflow practice |

---

## 5. Core Features (MVP)
| Feature | Description |
|----------|--------------|
| **Add Courses & Deadlines** | Form to add new tasks (Course Name, Type, Due Date) |
| **Dashboard View** | Displays all upcoming tasks |
| **Countdown Timer** | Shows “X days left” until due date |
| **Panic Meter** | Calculates stress level: `panic_level = tasks_due_soon / total_tasks` |
| **Progress Bar** | Shows % of completed tasks |
| **CRUD Support** | Full add, update, delete, and filter-by-date functionality |

---

## 6. Optional Features (If Time Allows)
- Upload syllabus files (just store filename, no parsing).  
- Email reminders using Flask-Mail.  
- Basic login system using Flask-Login.  

---

## 7. Team Roles

| Role | Responsibilities |
|------|------------------|
| **Backend Developer** | Implements Flask routes and database logic (CRUD) |
| **Frontend Developer** | Designs dashboard and HTML templates with Tailwind |
| **Database Developer** | Creates and manages SQLite models |
| **Tester** | Builds unit tests and verifies route outputs |
| **Project Manager / Reviewer** | Oversees branching, reviews merge requests, ensures deadlines |

---

## 8. Deliverables

| File / Folder | Description |
|----------------|--------------|
| `src/code.py` | Main Flask application |
| `src/models.py` | SQLite models and schema definitions |
| `src/templates/` | HTML files (`index.html`, `dashboard.html`) |
| `src/static/` | Tailwind CSS and JavaScript assets |
| `src/requirements.txt` | List of dependencies |
| `tests/test_code.py` | Test cases for the project |
| `docs/charter.md` | Project charter |
| `docs/requirements.md` | Functional specifications |
| `docs/test_plan.md` | Testing strategy and test cases |
| `docs/test_report.md` | Testing results for test cases |

---

## 9. Workflow
1. Create an **issue and branch** for each core function or feature.  
2. Each team member works in their own **feature sub-branch**.  
3. Another member writes tests for that feature.  
4. A reviewer checks the pull request before merging.  
5. Merge completed, verified features into the main branch.

---

## 10. Timeline (5 Weeks)

| Week | Focus | Deliverables |
|------|--------|--------------|
| **1** | **Brainstorm & Plan** | Brainstorm project ideas, finalize concept (FML), draft project charter. |
| **2** | **Setup** | Initialize Flask app, configure mySQL database, create basic HTML layout. |
| **3** | **CRUD Logic** | Implement `add`, `update`, `delete`, `today`, and `tomorrow` functions. |
| **4** | **Dashboard & Panic Meter** | Add countdown timers, progress bar, and panic meter; apply Tailwind styling. |
| **5** | **Test & Demo** | Write test cases, refine UI, and record short demo video. |

---

## 11. Success Criteria
The project will be considered successful if:
- All CRUD operations work with persistent SQLite storage.  
- Dashboard displays upcoming tasks with countdowns.  
- Panic meter and progress bar are functional.  
- The app runs locally with no setup issues.  
- Team follows branching and review workflow.  

---

**FML** is designed to be achievable within 5 weeks — focusing on practical web development skills, teamwork, and creating a usable, visually clear student productivity tool.
