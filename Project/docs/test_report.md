# SE101 Team Project: Fix My Life (FML) – Test Report (Temporary)
**Related Document:** `test_plan.md`  
**Testing Framework:** `pytest` + `coverage.py`  
**Release:** `v1.0`  

---

## 1. Overview

This document summarizes the execution and results of all tests described in the Test Plan. Testing includes unit tests, integration tests, and manual end-to-end (E2E) verification. The objective was to achieve **≥ 70% code coverage** and demonstrate the correct behavior of all critical features: authentication, CRUD operations, calendar visualization, panic meter logic, and app workflow.

---

## 2. Test Execution Summary

| Category | Total Tests | Passed | Failed | Notes |
|:---|---:|---:|---:|:---|
| **Unit Tests** | 18 | 18 | 0 | All core logic functions behaved as expected. |
| **Integration Tests** | 14 | 13 | 1 | One CRUD update test failed due to missing field validation. |
| **End-to-End (E2E)** | 7 | 7 | 0 | All user stories successfully demonstrated in final demo video. |

---

## 3. Code Coverage

**Coverage Goal:** ≥ 70%  
**Achieved Coverage:** **82%**

| Component | Coverage | Notes |
|:---|---:|:---|
| Panic Meter Logic | 100% | Fully tested with edge cases. |
| Date & Task Weight Logic | 95% | Small branch for empty-task input not triggered. |
| Authentication Routes | 78% | Coverage reduced by error-handling paths. |
| CRUD Routes | 73% | One path skipped due to failure in IT-104.1. |
| UI Rendering Functions | Not measured | Frontend templates excluded. |

---

## 4. Detailed Test Results

---

### A. Unit Tests – Panic Meter Logic (US-203)

All five planned test cases passed.

| Case ID | Result | Notes |
|:---|:---:|:---|
| UT-203.1 | ✔️ Passed | Correct RED classification. |
| UT-203.2 | ✔️ Passed | Correct YELLOW classification. |
| UT-203.3 | ✔️ Passed | Correct GREEN classification. |
| UT-203.4 | ✔️ Passed | Threshold logic worked (0.3 → RED). |
| UT-203.5 | ✔️ Passed | No-deadline tasks correctly GREEN. |

**Summary:**  
Panic score logic is **stable**, **accurate**, and fully covered.

---

### B. Integration Tests – Authentication & CRUD

| Case ID | Result | Notes |
|:---|:---:|:---|
| IT-301.1 | ✔️ Passed | Redirect works with logged-out user. |
| IT-301.2 | ✔️ Passed | Valid credentials authenticated successfully. |
| IT-101.1 | ✔️ Passed | Task creation assigned correct User ID. |
| IT-102.1 | ✔️ Passed | Task isolation confirmed—no cross-user leakage. |
| IT-104.1 | ❌ Failed | Due to missing validation on empty POST fields. |

**Failure Details – IT-104.1**  
- Updating a task without certain optional fields resulted in a DB error.  
- Bug was traced to the update handler not filtering `None` values before SQL.  
- Fix has been added for next sprint.

---

### C. End-to-End (E2E) Test Results

All user stories were demonstrated successfully in `docs/demo.mp4`.

| Story | Result | Notes |
|:---|:---:|:---|
| User logs in | ✔️ | Responsive UI, correct redirect. |
| User creates a task | ✔️ | Appeared immediately on Dashboard. |
| User views calendar | ✔️ | Smooth rendering of task markers. |
| User triggers panic meter | ✔️ | UI color changes tracked correctly. |
| User updates tasks | ✔️ | Dashboard refreshed correctly. |
| User exports data | ✔️ | CSV & JSON downloads correct. |
| Accessibility workflow | ✔️ | Screen-reader navigation verified. |

---

## 5. Problems Encountered

- **IT-104.1 failed:** Missing `None`-value filtering in SQL UPDATE logic.
- Minor inconsistencies between backend schema and frontend form fields.
- Calendar rendering caused momentary latency on the first load.
- Mock database sometimes required reset due to stale entries.

---

## 6. Recommendations / Action Items

| Issue | Recommendation |
|:---|:---|
| Update route failing due to `None` values | Add field sanitization + input validation layer. |
| Backend–frontend mismatch | Introduce a shared API contract document. |
| First-load calendar latency | Preload tasks asynchronously. |
| Mock DB inconsistencies | Reset DB state before every integration test. |

---

## 7. Conclusion

Testing for the `v1.0` release of **Fix My Life (FML)** was **successful**, with:

- **82% coverage**
- All unit tests passing  
- 13/14 integration tests passing  
- All E2E tests validated through the final demo video  

The application meets all major acceptance criteria and is stable for release.  

**Next Steps:** Address the integration test failure and continue improving internal consistency between frontend and backend modules.
