# Requirements Specification: To-Do Application —

## 1. Introduction

### 1.1 Purpose
The purpose of the To-Do Application is to provide a simple and reliable system for tracking tasks. The system enables users to record what they need to do, categorize tasks, set due dates, and monitor progress through task completion.

### 1.2 Scope
This application manages a user’s tasks, allowing the addition, update, deletion, and retrieval of tasks. Each task includes descriptive and time-related data, enabling sorting and filtering based on due dates.

The system will be implemented as a Python program with database integration (MySQL), supported by automated unit tests.

---

## 2. User Needs

| User Need ID | Description |
|---------------|-------------|
| **UN-1** | Users need to record tasks with meaningful descriptions and deadlines. |
| **UN-2** | Users need to categorize tasks for better organization. |
| **UN-3** | Users need to view which tasks are due soon, today, or tomorrow. |
| **UN-4** | Users need to mark tasks as completed and remove or update them as necessary. |
| **UN-5** | Users need the system to prevent duplication and data inconsistency. |

---

## 3. System Description

### 3.1 Overview
The To-Do Application is a data-driven system that manages task information through structured records stored in a MySQL database. Each task is represented by a tuple containing descriptive, categorical, and temporal attributes.

### 3.2 System Model
Each task is represented as:

```
(item, type, started, due, done)
```

### 3.3 Database Schema
**Table:** `ToDoData`

| Column | Type | Description | Constraints |
|---------|------|-------------|--------------|
| `item` | VARCHAR(255) | Unique description of task | PRIMARY KEY |
| `type` | VARCHAR(255) | Category (e.g., Schoolwork, Shopping) | NOT NULL |
| `started` | DATETIME | Automatically recorded creation time | NOT NULL |
| `due` | DATETIME | Deadline for the task | NOT NULL |
| `done` | DATETIME | Completion time (null if incomplete) | NULL |

---

## 4. Functional Requirements

| ID | Requirement Description | Source (User Need) |
|----|--------------------------|--------------------|
| **FR-1** | The system shall allow adding a task with a unique `item` field. | UN-1 |
| **FR-2** | The system shall prevent addition of duplicate task names. | UN-5 |
| **FR-3** | The system shall record the timestamp automatically when a task is added. | UN-1 |
| **FR-4** | The system shall allow users to update existing task details (e.g., due date, type, completion). | UN-4 |
| **FR-5** | The system shall allow deleting an existing task. | UN-4 |
| **FR-6** | The system shall retrieve the next task based on the earliest `due` date among incomplete tasks. | UN-3 |
| **FR-7** | The system shall list all tasks due today. | UN-3 |
| **FR-8** | The system shall list all tasks due tomorrow. | UN-3 |
| **FR-9** | The system shall store all data persistently in a MySQL database. | UN-1 |
| **FR-10** | The system shall provide error handling for non-existent tasks during updates or deletions. | UN-5 |

---

## 5. Non-Functional Requirements

| ID | Requirement Description |
|----|--------------------------|
| **NFR-1** | The system shall ensure task uniqueness by enforcing `item` as a primary key in the database. |
| **NFR-2** | The system shall respond to all valid commands (add, update, delete, retrieve) within 2 seconds. |
| **NFR-3** | The system shall be implemented in Python 3 and integrated with MySQL. |
| **NFR-4** | The system shall be tested using `pytest` with a minimum of one test per functional requirement. |
| **NFR-5** | The system shall maintain data integrity in case of concurrent updates or failed operations. |

---

## 6. System Components and Interactions

### 6.1 Components
- **Task Manager Module (`todo.py`)**
  - Implements core functions: `add`, `update`, `delete`, `next`, `today`, `tomorrow`.
- **Database Layer (`mysql_connector.py`)**
  - Handles CRUD operations with the MySQL `ToDoData` table.
- **Testing Module (`test_todo.py`)**
  - Defines test cases for all functional requirements using `pytest`.

### 6.2 Function Overview
| Function | Input | Output | Description |
|-----------|--------|---------|-------------|
| `add(task)` | tuple | confirmation / error | Adds a unique task to the database. |
| `update(task)` | tuple | confirmation / error | Updates existing task fields. |
| `delete(task)` | item | confirmation / error | Removes task from database. |
| `next()` | none | task tuple | Returns earliest due incomplete task. |
| `today()` | none | list of tuples | Returns all tasks due today. |
| `tomorrow()` | none | list of tuples | Returns all tasks due tomorrow. |

---

## 7. Traceability Matrix

| User Need | Functional Requirement(s) | Test Case(s) |
|------------|----------------------------|---------------|
| UN-1 | FR-1, FR-3, FR-9 | TC-1, TC-2, TC-9 |
| UN-2 | FR-4 | TC-4 |
| UN-3 | FR-6, FR-7, FR-8 | TC-6, TC-7, TC-8 |
| UN-4 | FR-4, FR-5 | TC-4, TC-5 |
| UN-5 | FR-2, FR-10 | TC-2, TC-10 |

---

## 8. Testing Plan Overview
Each functional requirement will have at least one unit test verifying correct behavior and one negative test ensuring proper error handling.

| ID | Test Objective | Expected Result |
|----|-----------------|-----------------|
| **TC-1** | Add a valid, unique task | Task added successfully |
| **TC-2** | Attempt to add duplicate task | Error raised |
| **TC-3** | Retrieve next due task | Returns earliest due task |
| **TC-4** | Update an existing task | Task details updated |
| **TC-5** | Delete an existing task | Task removed successfully |
| **TC-6** | Get tasks due today | Returns only today’s tasks |
| **TC-7** | Get tasks due tomorrow | Returns only tomorrow’s tasks |
| **TC-8** | Update non-existent task | Error raised |
| **TC-9** | Verify MySQL persistence | Data remains after reload |
| **TC-10** | Verify all function responses under 2s | Performance check passed |

---

## 9. Future Enhancements
- Multi-user support with login and user-specific task tables.  
- Web-based or GUI interface for task management.  
- Task reminders and notifications.  
- Sorting and filtering by type or completion status.

---

**End of Document**
