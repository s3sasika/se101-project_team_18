# SE101 Team Project: Fix My Life (FML) – System Requirements

**Purpose:** This document outlines the high-level functional and non-functional requirements for the To-Do App Evolution project (v1.0 MVP).

---

### 1. Functional Requirements (FR)

These define the specific behaviors and capabilities of the system.

| ID | Requirement | Related User Stories |
|:---|:---|:---|
| **FR-1.0** | **User Authentication:** The system SHALL allow users to register, log in, and log out. All core task management features MUST be restricted to the authenticated, owning user. | US-301, US-302, US-303 |
| **FR-2.0** | **Task Creation (CRUD - C):** The system SHALL provide an interface to create new tasks with at minimum a **Task Name** and **Status** (`Pending` by default). All other fields (Due Date, Course, Type, Description) are optional. | US-101 |
| **FR-3.0** | **Task Read/View (CRUD - R):** The system SHALL display a dashboard listing the user's tasks, filtered by status. It MUST include quick filters for `today()`, `tomorrow()`, and `next()` (all tasks). | US-102, US-204 |
| **FR-4.0** | **Task Update (CRUD - U):** The system SHALL provide a dedicated form to modify any attribute of an existing task. A simple action SHALL allow marking a task as `Completed`. | US-104, US-103 |
| **FR-5.0** | **Task Deletion (CRUD - D):** The system SHALL allow the permanent deletion of a task record without an intermediary confirmation pop-up. | US-105 |
| **FR-6.0** | **Panic Meter Display:** The system SHALL calculate and display a visual **Panic Score** (Green/Yellow/Red) based on the weighted proximity of pending tasks. | US-203 |
| **FR-7.0** | **Progress Tracking:** The system SHALL calculate and display the user's overall completion percentage based on total tasks. | US-202 |
| **FR-8.0** | **Countdown Display:** The system SHALL show the days remaining (or days overdue) for any pending task with a defined Due Date. | US-201 |

---

### 2. Non-Functional Requirements (NFR)

These define criteria for judging the operation of the system, rather than specific behaviors.

| ID | Requirement | Metric / Goal | Category |
|:---|:---|:---|:---|
| **NFR-1.0** | **Performance - CRUD:** The system MUST complete all basic CRUD operations (Create, Read, Update, Delete) within **500 milliseconds** under a single-user load. | Measured Latency: $\leq 500$ ms. | Performance |
| **NFR-2.0** | **Testability & Quality:** The system MUST be delivered with automated tests covering the core logic and routes. | Test Coverage: $\geq 70\%$. | Quality |
| **NFR-3.0** | **Maintainability:** The codebase MUST use clear, meaningful commit messages and adhere to Python style guides (e.g., PEP 8). | Git Hygiene & Code Review Pass. | Maintainability |
| **NFR-4.0** | **Security:** The system MUST store all user passwords as a secure hash (e.g., using Flask-Bcrypt or similar). | Password Hashing Standard: SHA-256 or better. | Security |
| **NFR-5.0** | **Usability:** The user interface MUST be visually clear, simple, and utilize the defined Tailwind CSS styling. | User Manual & Demo Pass. | Usability |
| **NFR-6.0** | **Deployment:** The application MUST be fully runnable locally on any standard environment using the instructions in `README.md`. | Reproducibility: 100%. | Operational |