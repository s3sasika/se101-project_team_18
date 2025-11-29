# SE101 Team Project: Fix My Life (FML) – User Stories

**Goal:** Provide clear, traceable user needs and system structure for the MVP (v1.0).

---

### A. Core Task Management (CRUD)

| ID | User Story | Acceptance Criteria (AC) | Priority | Component |
|---|---|---|---|---|
| **US-101** | **As a User, I can add a new task** to my list with a name and optional details. | **AC-101.1:** A dedicated form exists for task creation. **AC-101.2:** Only **Task Name** and **Status** (`Pending` by default) are mandatory fields. **AC-101.3:** Optional fields include Course Name, Type, Description, and Due Date. **AC-101.4:** After submission, the user is redirected to the Dashboard showing the new task. | **High** | `src/routes.py`, `src/models.py` |
| **US-102** | **As a User, I can view all my pending and completed tasks** in a consolidated list on the main dashboard. | **AC-102.1:** The dashboard lists tasks, showing **Task Name**, Due Date (if present), Course Name, and Status. **AC-102.2:** Tasks must be filtered to show **only** tasks belonging to the currently logged-in User. | **High** | `src/routes.py`, `src/templates/` |
| **US-103** | **As a User, I can easily mark a pending task as completed** from the dashboard. | **AC-103.1:** A button or checkbox is present next to each pending task to change its status to `Completed`. **AC-103.2:** Marking a task as complete updates the database record and refreshes the Dashboard (no popups needed). | **High** | `src/routes.py` |
| **US-104** | **As a User, I can update the details of an existing task** via a dedicated edit form. | **AC-104.1:** Clicking an 'Edit' button redirects the user to a form pre-filled with the current task data. **AC-104.2:** Any field (mandatory or optional) can be updated via this form. **AC-104.3:** No pop-up confirmation is required for saving the update. | **High** | `src/routes.py`, `src/templates/` |
| **US-105** | **As a User, I can permanently delete a task** from my list. | **AC-105.1:** A 'Delete' button is available for each task. **AC-105.2:** No confirmation pop-up is required; the task is deleted upon clicking and the dashboard is refreshed. | **High** | `src/routes.py` |

---

### B. Data Visualization & Metrics

| ID | User Story | Acceptance Criteria (AC) | Priority | Component |
|---|---|---|---|---|
| **US-201** | **As a User, I can see a countdown timer** for tasks with a Due Date. | **AC-201.1:** For pending tasks with a Due Date, the dashboard displays "X days left." **AC-201.2:** If a task is overdue, it displays "Overdue by X days" and is visually highlighted. | **High** | `src/logic.py`, `src/templates/` |
| **US-202** | **As a User, I can view a Progress Bar** showing the percentage of tasks I have completed. | **AC-202.1:** The progress bar calculation is: `(Total Completed Tasks) / (Total Tasks) * 100`. **AC-202.2:** The calculation includes tasks *with* and *without* Due Dates. | **High** | `src/logic.py`, `src/templates/` |
| **US-203** | **As a User, I can see a 'Panic Meter'** that visually indicates my current stress level based on upcoming deadlines. | **AC-203.1:** The meter calculates a **Panic Score** using the formula: $$ \text{Panic Score} = \frac{\sum (\text{Task Weight})}{\text{Total Number of PENDING Tasks}} $$ **AC-203.2:** Weights are: Today (**3**), Tomorrow (**2**), Day After Tomorrow (**1**), >2 Days Away or No Due Date (**0**). **AC-203.3:** The meter uses color thresholds: **Green** (Score < 0.1), **Yellow** (0.1 $\leq$ Score < 0.3), **Red** (Score $\geq$ 0.3). | **High** | `src/logic.py`, `src/templates/` |
| **US-204** | **As a User, I can filter the task list** to quickly see what is due "today", "tomorrow", or "next" (all). | **AC-204.1:** Dedicated buttons/links exist for `today()`, `tomorrow()`, and `next()` (all tasks). **AC-204.2:** `today()` only shows pending tasks due on the current calendar day. **AC-204.3:** `tomorrow()` only shows pending tasks due on the next calendar day. | **High** | `src/routes.py`, `src/templates/` |

---

### C. Authentication & System

| ID | User Story | Acceptance Criteria (AC) | Priority | Component |
|---|---|---|---|---|
| **US-301** | **As a User, I can create an account and log in** to access my personal tasks. | **AC-301.1:** A registration page allows users to create a new account (username/password). **AC-301.2:** A login page authenticates existing users using Flask-Login. **AC-301.3:** Tasks created are associated with the logged-in user ID. | **High** | `src/auth.py`, `src/models.py` |
| **US-302** | **As a User, I can log out** to secure my session. | **AC-302.1:** A clear 'Logout' button is present on the dashboard. **AC-302.2:** Clicking 'Logout' clears the session and redirects the user to the Login page. | **High** | `src/auth.py` |
| **US-303** | **As a User, I should not be able to access the dashboard or CRUD functions** without logging in. | **AC-303.1:** All main routes are protected using a Flask-Login decorator (e.g., `@login_required`). **AC-303.2:** Unauthenticated access attempts redirect to the Login page. | **High** | `src/auth.py`, `src/routes.py` |