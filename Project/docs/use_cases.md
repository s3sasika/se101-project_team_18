# SE101 Team Project: Fix My Life (FML) – Use Cases

**Purpose:** To describe the external behavior of the system by defining a sequence of actions between the Actor (User) and the System.

---

| Use Case ID | Use Case Name | Actor | Description | User Stories Covered |
|:---|:---|:---|:---|:---|
| **UC-1** | **Manage Account** | User | The user registers for an account, successfully logs in to establish a session, and logs out to secure it. The system enforces that all personal data is inaccessible without a valid login. | US-301, US-302, US-303 |
| **UC-2** | **Create Task** | User | The user provides the mandatory **Name** and optional details (**Due Date, Course, Type**) to add a new academic commitment, which is then associated with their User ID. | US-101 |
| **UC-3** | **View Tasks** | User | The user navigates to the Dashboard to view their filtered (all, today, tomorrow) list of pending and completed tasks, all specific to their account. | US-102, US-204 |
| **UC-4** | **Modify Task** | User | The user navigates to an edit form to change any details of an existing task (e.g., changes the Due Date, updates the Description). | US-104 |
| **UC-5** | **Complete Task** | User | The user changes the status of a pending task to **Completed** from the dashboard, thereby removing it from the active metrics and updating the overall progress. | US-103, US-202 |
| **UC-6** | **Assess Stress** | User | The user views the dashboard metrics: the **Panic Meter** displays a stress color based on close, pending deadlines, and the **Countdown Timers** show days remaining for individual tasks. | US-201, US-203 |