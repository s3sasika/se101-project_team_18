# Test Plan: To-Do Application

## 1. Introduction

### 1.1 Purpose
This document outlines the testing strategy for the To-Do Application.  
The goal is to verify that all functional and non-functional requirements are satisfied through systematic testing using `pytest`.

### 1.2 Scope
Testing will focus on:
- Functional correctness of CRUD operations
- Validation of business logic (unique items, due dates)
- Data integrity within the MySQL database
- Performance of basic operations

---

## 2. Test Objectives

| Objective ID | Description |
|---------------|-------------|
| **TO-1** | Verify that tasks can be added, updated, and deleted correctly. |
| **TO-2** | Verify that duplicate task items are not allowed. |
| **TO-3** | Verify correct retrieval of tasks by due date (today, tomorrow, next). |
| **TO-4** | Verify data persistence and accuracy in the database. |
| **TO-5** | Verify that system responses are correct under normal and error conditions. |

---

## 3. Test Environment

| Component | Description |
|------------|-------------|
| **Language** | Python 3.x |
| **Testing Framework** | `pytest` |
| **Database** | MySQL (table `ToDoData`) |
| **Environment** | Local development machine |
| **Dependencies** | `mysql-connector-python`, `pytest` |

Before running tests, the database will be reset to ensure a consistent starting state.

---

## 4. Test Items

The following modules and functions will be tested:

| Module | Function | Description |
|---------|-----------|-------------|
| `todo.py` | `add(task)` | Adds a unique task to the database |
|  | `update(task)` | Updates details of an existing task |
|  | `delete(task)` | Removes a task from the database |
|  | `next()` | Returns the earliest due incomplete task |
|  | `today()` | Lists all tasks due today |
|  | `tomorrow()` | Lists all tasks due tomorrow |

---

## 5. Test Cases

### Functional Test Cases

| ID | Test Case | Description | Input | Expected Result |
|----|------------|-------------|--------|-----------------|
| **TC-1** | Add valid task | Add a new unique task | ("Buy groceries", "Personal", now, tomorrow, null) | Task successfully added |
| **TC-2** | Prevent duplicate task | Attempt to add the same `item` twice | Same as TC-1 | Error or rejection message |
| **TC-3** | Update existing task | Modify the `due` date of an existing task | Updated `due` date | Task record updated |
| **TC-4** | Delete existing task | Remove a task by `item` | "Buy groceries" | Task removed successfully |
| **TC-5** | Update non-existent task | Attempt to modify a task not in database | "Invalid item" | Error message returned |
| **TC-6** | Delete non-existent task | Attempt to delete task not in database | "Invalid item" | Error message returned |
| **TC-7** | Retrieve next task | Fetch the earliest due incomplete task | N/A | Returns correct task |
| **TC-8** | Tasks due today | Query for today’s tasks | N/A | Returns tasks with `due` = today |
| **TC-9** | Tasks due tomorrow | Query for tomorrow’s tasks | N/A | Returns tasks with `due` = tomorrow |
| **TC-10** | Database persistence | Restart and re-query tasks | N/A | Data remains unchanged |

---

### Non-Functional Test Cases

| ID | Test Case | Description | Metric | Expected Result |
|----|------------|-------------|---------|-----------------|
| **TC-11** | Performance under normal load | Execute 100 add/update operations | Response time | < 2 seconds per operation |
| **TC-12** | Data integrity | Verify database constraints (unique item) | Schema enforcement | No duplicate entries allowed |
| **TC-13** | Error handling | Simulate malformed inputs | Invalid data types | Graceful error handling, no crash |

---

## 6. Test Data

Example data used for testing:

| item | type | started | due | done |
|------|------|----------|------|------|
| "Math 115 Assignment 3" | "Schoolwork" | 2025-11-03 10:00 | 2025-11-05 23:59 | NULL |
| "Buy groceries" | "Shopping" | 2025-11-03 12:00 | 2025-11-04 18:00 | NULL |
| "Phone Home" | "Personal" | 2025-11-03 14:00 | 2025-11-03 20:00 | NULL |

---

## 7. Traceability Matrix

| Requirement ID | Test Case(s) |
|----------------|--------------|
| **FR-1** | TC-1 |
| **FR-2** | TC-2 |
| **FR-3** | TC-1 |
| **FR-4** | TC-3, TC-5 |
| **FR-5** | TC-4, TC-6 |
| **FR-6** | TC-7 |
| **FR-7** | TC-8 |
| **FR-8** | TC-9 |
| **FR-9** | TC-10 |
| **FR-10** | TC-5, TC-6, TC-13 |
| **NFR-1** | TC-12 |
| **NFR-2** | TC-11 |
| **NFR-4** | All TC-1 to TC-13 |

---

## 8. Test Execution Plan

| Phase | Activity | Responsible |
|--------|-----------|--------------|
| **1. Setup** | Initialize test database, configure `pytest` | Developer |
| **2. Unit Testing** | Execute all `test_todo.py` test cases | Developer |
| **3. Integration Testing** | Verify MySQL connection and data flow | Developer |
| **4. Review & Fix** | Document and fix all failed test cases | Team |
| **5. Verification** | Confirm all requirements satisfied | Team |

---

## 9. Acceptance Criteria

The To-Do Application will be accepted if:
- All functional and non-functional test cases pass.
- No critical or high-severity defects remain open.
- The system performs reliably under normal usage.
- All data operations maintain consistency and integrity.

---

**End of Document**
