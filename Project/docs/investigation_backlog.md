# SE101 Team Project: Fix My Life (FML) – Investigation & Backlog Issues

**Purpose:** To log critical issues and future investigation items not covered by the main Sprint-assigned issues. This list includes the major missing issues for Sprints 3, 4, and 5.

---

### Backlog/Missing Issues to Create

These issues must be added to the GitLab Issue Board and assigned to the correct Milestones/Sprints.

| Title | Priority | Target Sprint | Notes/US Reference |
|:---|:---|:---|:---|
| Implement User Registration (Sign Up) | High | **Sprint 3** | Create `User` model, form, and route to allow a new user to register. (US-301) |
| Implement User Login/Logout | High | **Sprint 3** | Set up `Flask-Login` and the routes for secure session management. (US-301, US-302) |
| **Refactor:** Secure Routes & Task Filter by User | Critical | **Sprint 3** | Modify all routes with `@login_required` and update all Task queries to filter by the logged-in User ID. (US-303, US-102) |
| Implement Panic Meter Logic & Display | Critical | **Sprint 4** | Code the weighted score calculation (US-203) and implement the visual Green/Yellow/Red indicator using Tailwind CSS. |
| Implement Progress Bar Logic & Display | High | **Sprint 4** | Calculate and visually represent the percentage of completed tasks (US-202). |
| Implement Countdown Timer | High | **Sprint 4** | Code the logic to display "X days left" or "Overdue by X days" (US-201). |
| Write Integration Tests for Authentication | High | **Sprint 5** | Test login success/failure, unauthorized route access, and Task isolation (IT-301.x). |
| Write Unit Tests for Panic Meter Logic | High | **Sprint 5** | Write `pytest` tests to cover all thresholds and weighting scenarios (UT-203.x). |
| Draft User Manual (`docs/user_manual.md`) | Medium | **Sprint 5** | Simple guide for end-users on how to use the app. |
| Record Final Demo Video (`docs/demo.mp4`) | High | **Sprint 5** | 2-4 minute walkthrough demonstrating all user stories. |

### Future/Stretch Investigation (Post-MVP)

| Title | Priority | Notes/Context |
|:---|:---|:---|
| Investigate Syllabus File Upload | Low | Research libraries for storing file metadata and handling basic uploads (charter option). |
| Implement Email Reminders | Low | Research Flask-Mail integration for sending reminders based on Due Date. |
| **Improve Panic Meter Curve** | Low | Investigate using a non-linear function (like a logistic curve) for more accurate "panic" representation, instead of the current linear weighted score. |