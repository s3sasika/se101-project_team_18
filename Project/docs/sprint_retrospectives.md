# Sprint Retrospectives: Project Team 18

This document contains retrospectives for each sprint of the Fix My Life (FML) project.

---

## Sprint [1]

### 1. Goals of the Sprint
- Implement add(), update(), delete(), next(), today(), tomorrow() functions in the ToDoApp
- Provide the above functions with test cases, and ensure the functionality
- Merge the implemented function to the master branche
- Implement a starting frontend for the FML project

### 2. What Went Well
- All planned backend functions (add, update, delete, next, today, tomorrow) were successfully implemented.
- Comprehensive test cases were written, and all core functionalities passed their tests.
- The backend code was merged into the master branch with minimal conflicts.
- The initial frontend for the FML project was completed and integrated smoothly.
- Team members were able to complete tasks on time and support each other when needed.

### 3. What Didn’t Go Well
- Some minor confusion occurred regarding who was working on which task at certain points.
- A few moments of duplicated effort happened due to unclear communication.
- Coordinating merge timing across branches was slightly messy initially.

### 4. Action Items / Improvements
- Improve clarity in task assignments by updating the GitHub board more frequently.
- Communicate progress more proactively—short check-ins or status updates during work sessions.
- Standardize branch naming and merging practices to avoid small conflicts.
- Continue writing clear commit messages to track changes easily.

### 5. Team Feedback
- Overall, the sprint went very well and the team is satisfied with the progress made.
- Members appreciated the smooth collaboration and willingness to help each other.
- Improved communication will help future sprints run even more efficiently.
- The team is excited to continue building out FML and refining both backend and frontend features.

---

## Sprint [2]

### 1. Goals of the Sprint
- Set up the database schema for To-Do storage.
- Implement the database connector module.
- Implement CREATE To-Do operation.
- Implement READ (single To-Do) operation.
- Implement READ (list of user’s To-Do items) operation.
- Implement UPDATE To-Do operation.
- Implement DELETE To-Do operation.
- Add error handling and return codes for all CRUD operations.
- Integrate the SQL backend with existing API endpoints.
- Implement user-scoped To-Dos to ensure proper data isolation.

### 2. What Went Well
- The database schema was successfully designed and implemented early in the sprint.
- CRUD operations (create, read, update, delete) were fully developed and tested.
- The database connector module worked reliably after initial testing.
- User-scoped To-Dos were correctly implemented, ensuring data privacy.
- The API endpoints were partially integrated with the SQL backend, and most features worked as expected.
- Team members handled the increased complexity of backend–database integration well.

### 3. What Didn’t Go Well
- Integrating the backend with the frontend was more challenging than expected, especially toward the end of the sprint.
- A few bugs surfaced during the SQL + backend integration that slowed down progress.
- Some API responses were inconsistent initially due to incomplete error handling.
- Communication gaps led to occasional confusion about who was handling specific integration tasks.

### 4. Action Items / Improvements
- Strengthen communication during integration-heavy tasks by having short sync-ups or posting status updates more frequently.
- Create clearer documentation for backend endpoints and expected return formats to help frontend development.
- Expand automated tests to cover more edge cases, especially for error-handling logic.
- Establish a more defined process for backend–frontend integration to prevent late sprint issues.
- Improve local development setup instructions so all team members can test integrations more easily.

### 5. Team Feedback
- The team felt this sprint was more challenging due to the complexity of database integration.
- Despite the difficulties, everyone stepped up and contributed to solving blockers.
- Members appreciated the collaborative debugging sessions and the opportunity to learn more about backend architecture.
- With clearer communication and earlier integration testing, future sprints will likely run much more smoothly.
- Overall, the team is proud of completing foundational backend features that will support the rest of the project.

---

## Sprint [3]

### 1. Goals of the Sprint
- Implement the calendar view on the frontend.
- Implement user login and logout functionality.
- Implement the countdown timer feature.
- Implement user registration (sign-up flow).
- Add task categories and filtering options.
- Implement data export functionality (CSV/JSON).
- Develop panic meter logic and create a user-facing display for it.
- Conduct an accessibility audit and apply necessary UI/UX fixes.

### 2. What Went Well
- The sprint ran smoothly overall, with steady progress across all major features.
- The calendar view was successfully integrated into the existing frontend layout.
- Login, logout, and registration workflows now function reliably and are visually polished.
- Task categories and filtering significantly improved the usability of the dashboard.
- The countdown timer and panic meter features were implemented cleanly and add engaging interactivity.
- Data export (CSV/JSON) works consistently and provides a useful tool for users.
- Accessibility improvements enhanced contrast, screen reader compatibility, and keyboard navigation.
- Collaboration between team members felt fluid and efficient throughout the sprint.

### 3. What Didn’t Go Well
- A few minor bugs surfaced when connecting some frontend features to backend endpoints, but they were resolved quickly.
- Styling inconsistencies appeared across some components due to parallel development, requiring additional cleanup.
- Initial calendar rendering performance needed optimization for smooth navigation.

### 4. Action Items / Improvements
- Establish a shared UI style guide to keep visual design consistent across components.
- Expand end-to-end testing to cover new frontend features, especially filters and authentication flows.
- Begin frontend–backend integration earlier in the sprint to catch connection issues sooner.
- Document the new panic meter and export components so future developers can extend them easily.
- Continue improving accessibility, especially for keyboard-only users.

### 5. Team Feedback
- The team felt this sprint was enjoyable and productive, with fewer blockers than previous sprints.
- Members appreciated how smoothly frontend collaboration went.
- The new visual features (calendar, panic meter, timer) boosted team morale by making the app feel more “real.”
- Everyone agreed that the project is becoming more cohesive, and workflows are improving each sprint.
