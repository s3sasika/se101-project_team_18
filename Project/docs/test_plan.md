# SE101 Team Project: Fix My Life (FML) – Test Plan

**Testing Framework:** `pytest` and `coverage.py`
**Goal:** Achieve $\geq 70\%$ code coverage for the `v1.0` release.

---

### A. Test Strategy

| Test Type | Focus | Tools / Location | Coverage Goal | Sprint |
|:---|:---|:---|:---|:---|
| **Unit Tests** | Individual functions (e.g., Panic Score calculation, date helpers). | `pytest` in `tests/test_logic.py` | High (100% for core logic) | S5 |
| **Integration Tests** | Flask routes, database interaction, and Authentication workflow. | `pytest` with a Flask test client in `tests/test_app.py` | Focus on happy/unhappy path for all CRUD and Auth functions. | S5 |
| **End-to-End (E2E) Tests** | (Manual/Demo) Verification of full user workflow, including UI/UX. | Final Video Demo (`docs/demo.mp4`) | Full US-acceptance. | S5 |

---

### B. Key Test Cases (Unit & Integration)

#### I. Unit Tests for Panic Meter Logic (US-203)

Test the `calculate_panic_score(pending_tasks)` function, where a task's weight is based on days remaining (Today=3, Tomorrow=2, Day+2=1, Else=0).

| Case ID | Description | Setup | Expected Result (Score / Color) | US |
|:---|:---|:---|:---|:---|
| **UT-203.1** | **Red Panic** | 10 Pending Tasks Total. 3 Due Today (Weight 3). 0 Due Tomorrow/Day+2. | Panic Score = $(3\times3)/10 = 0.9$. **RED** (0.9 $\geq$ 0.3). | US-203 |
| **UT-203.2** | **Yellow Panic** | 20 Pending Tasks Total. 1 Due Today (Weight 3). 1 Due Tomorrow (Weight 2). 0 Due Day+2. | Panic Score = $(3+2)/20 = 0.25$. **YELLOW** (0.1 $\leq$ 0.25 < 0.3). | US-203 |
| **UT-203.3** | **Green Panic** | 30 Pending Tasks Total. 1 Due Day+2 (Weight 1). All others >2 days away or no date. | Panic Score = $1/30 \approx 0.033$. **GREEN** (0.033 < 0.1). | US-203 |
| **UT-203.4** | **Edge Case (Yellow/Red Threshold)** | 10 Pending Tasks Total. 1 Due Today. | Panic Score = $3/10 = 0.3$. **RED** (0.3 $\geq$ 0.3). | US-203 |
| **UT-203.5** | **No Deadlines** | 5 Pending Tasks Total. All have NO Due Date. | Panic Score = $0/5 = 0.0$. **GREEN** (0.0 < 0.1). | US-203 |

#### II. Integration Tests for Authentication & CRUD (Sprints 2 & 3)

Tests use a Flask test client.

| Case ID | Description | Precondition | Test Action | Expected Result | US |
|:---|:---|:---|:---|:---|:---|
| **IT-301.1** | **Unauthorized Access** | User is logged out. | Attempt GET request to `/dashboard`. | HTTP Status Code **302** (Redirect to `/login`). | US-303 |
| **IT-301.2** | **Successful Login** | User exists in DB. | POST valid credentials to `/login`. | Successful login; `/dashboard` returns HTTP **200**. | US-301 |
| **IT-101.1** | **Task Creation** | User is logged in. | POST request to `/add_task` with **only** a Task Name. | Task is found in DB, associated with the **current User ID**, Status=`Pending`. | US-101 |
| **IT-102.1** | **Task Isolation (Security)** | User A and User B both have 1 task. User A is logged in. | GET request to `/dashboard`. | Only User A's task is displayed. User B's task is **not** present in the response. | US-102 |
| **IT-104.1** | **Task Update** | User is logged in. Task 1 exists. | POST request to `/edit_task/1` to change Due Date and Course. | Task 1 is updated in the DB with the new values. | US-104 |