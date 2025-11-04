# Project Charter: Web-Accessible To-Do Application

**Project Title:** Development of a Local Web-Accessible To-Do Application
**Team:** Project Team 18
**Date:** 2025-11-03

---

### 1. Project Goal

The primary goal of this project is to create a functional, local web-accessible To-Do application. We will develop a robust backend of task management functions that interact with a database, and then expose these functions through a web interface built using the Python Flask framework. This setup will allow a user to manage their personal tasks using a web browser running on their local machine.

---

### 2. Scope of Work

#### In Scope

-   **Core Backend Functionality (`todo.py`):**
    -   Implementation of six essential Python functions: `add()`, `update()`, `delete()`, `next()`, `today()`, and `tomorrow()`.
    -   Each function will perform specific database operations (e.g., `INSERT` for `add()`, `UPDATE` for `update()`, `DELETE` for `delete()`, `SELECT` for `next()`, `today()`, and `tomorrow()`).
    -   These functions will manage task attributes such as name, description, due date, and completion status.

-   **Database Integration and Security Model:**
    -   All task data will be stored persistently in a relational database.
    -   A `userid` column will be added to the task table to uniquely identify the owner of each task.
    -   For this project, the `userid` for all operations will be automatically determined from the current database server's logged-in user.
    -   All database queries initiated by the application (`SELECT`, `UPDATE`, `DELETE`) **must** include a `WHERE userid = '...'` clause. This crucial constraint ensures that users can only access and modify tasks associated with their own `userid`.

-   **Local Web Server and API (`app.py`):**
    -   Development of a lightweight web server using the Python Flask framework.
    -   Creation of specific HTTP API endpoints (routes) that correspond to each of the six backend functions. For example, a POST request to `/api/tasks/add` might trigger the `add()` function.
    -   The web server will handle incoming HTTP requests, parse input data (e.g., from JSON payloads), call the appropriate backend function, and return results as HTTP responses (e.g., JSON data, success/error codes).

-   **Required Documentation (`docs/`):**
    -   **`charter.md`:** This document, defining the project's foundational agreement.
    -   **`requirements.md`:** A detailed specification document for each of the six functions, outlining their expected inputs, outputs, preconditions, postconditions, and any specific logic.
    -   **`test_plan.md`:** A comprehensive document outlining the testing strategy, scope, types of tests (unit, integration via API), test data considerations, and definition of smoke and regression test suites.
    -   **`test_report.md`:** A summary of the executed tests, including success/failure rates, code coverage, and an assessment of application stability.

#### Out of Scope

-   **User Authentication and Authorization System:** The project will not include features for user registration, password management, or a dedicated login interface. User identity is implicitly tied to the database login.
-   **Public Web Deployment:** The application is designed to run locally (e.g., on `http://127.0.0.1:5000`) and will not be deployed to a public-facing server or cloud service.
-   **Advanced User Interface/Frontend Frameworks:** The web interface will be functional for interacting with the API, but will not involve complex UI/UX design, advanced JavaScript frameworks (like React, Angular, Vue), or extensive CSS styling. The focus is on backend and API functionality.
-   **Additional Documentation Deliverables:** Documents such as `user_stories.md`, `domain_model.md`, `use_cases.md`, or a `user_manual.md` are not part of the required deliverables for this specific project phase. *__(double check this)__

---

### 3. Deliverables

The successful completion of this project will be marked by the delivery of the following artifacts within the `To-Do-App` directory:

1.  **Source Code:**
    *   `src/todo.py`: The Python module containing the six implemented backend functions.
    *   `src/app.py`: The Python Flask application that provides the web API.
2.  **Test Code:**
    *   `tests/test_todo.py`: A comprehensive suite of automated unit and integration tests written using `pytest` to verify the correct behavior of all functions and API endpoints.
3.  **Documentation:**
    *   `docs/charter.md`: This project charter.
    *   `docs/requirements.md`: Detailed functional specifications.
    *   `docs/test_plan.md`: The strategy for testing.
    *   `docs/test_report.md`: The summary of test execution and outcomes.
4.  A fully integrated and reviewed `To-Do-App` feature branch, ready for final evaluation.

---

### 4. Team Roles and Responsibilities

All five members of Project Team 18 will actively contribute to the development effort. Specific roles are assigned to ensure project oversight and adherence to process.

-   **Scrum Master:** [To Be Decided]
    -   **Responsibilities:** Facilitates check-ins and other team meetings. Helps resolve impediments that hinder team progress. Ensures the team understands and follows the defined Git workflow and project guidelines. Acts as a liaison for external communications when needed.

-   **Product Owner:** [To Be Decided]
    -   **Responsibilities:** Serves as the primary point of contact for project requirements. Clarifies the details for each of the six functions and web API endpoints. Prioritizes tasks within the team's backlog to ensure the most critical work is addressed first.

-   **Development Team (All 5 Members):**
    -   **Responsibilities:** Designs, writes, and debugs the Python code for both the backend functions and the Flask web server. Creates automated test cases to verify functionality. Actively participates in code reviews, providing constructive feedback and ensuring code quality. Collaborates on problem-solving and technical decision-making.

---

### 5. Process and Workflow

-   **Git Workflow:** Development will strictly follow the provided Git branching strategy. A primary feature branch will be established for the entire `To-Do-App` project. Individual tasks (e.g., developing one function, creating tests for one function) will be carried out on separate sub-branches, typically named `issue-#-description`, branched off the main feature branch.
-   **Issue Tracking:** GitLab Issues will be used to track all work items, linking them to specific branches and merge requests for full traceability.
-   **Code Review and Merge Requests:** All code must be submitted for review via a Merge Request. Each Merge Request will be reviewed by a designated team member (the third team member, distinct from the developer and tester for that specific feature). Merge requests will only be approved and merged into the main feature branch once they meet quality standards and pass all associated tests.
-   **Testing Execution:** Automated tests will be run regularly, especially before merging code, to maintain a stable codebase.

---

### 6. Success Criteria

This project will be deemed successful if all of the following conditions are met:
-   The Flask web application successfully runs locally, and all six core task management functions are accessible and fully operational via their respective API endpoints.
-   All database operations correctly implement the `userid` filter, ensuring data security and isolation for the database-logged-in user.
-   The automated test suite achieves a high pass rate (e.g., 100% for critical tests) and the results are clearly presented in the `test_report.md`.
-   All four required documentation files (`charter.md`, `requirements.md`, `test_plan.md`, `test_report.md`) are complete, accurate, and finalized.
-   The `To-Do-App` feature branch is stable, reflects all merged work, and is ready for final submission.

---

### 7. Team Agreement

We, the members of Project Team 18, have reviewed and agreed upon the scope, deliverables, roles, and processes outlined in this project charter. We commit to working collaboratively to achieve the defined goals.