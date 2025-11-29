# SE101 Team Project: Fix My Life (FML) – Investigation & Backlog Issues

**Purpose:** To log critical issues and future investigation items not covered by the main Sprint-assigned issues. This list includes the major missing issues for Sprints 3, 4, and 5.

---

### Backlog/Missing Issues to Create

These issues must be added to the GitLab Issue Board and assigned to the correct Milestones/Sprints.

| Title | Priority | Target Sprint | Notes/US Reference |
|:---|:---|:---|:---|
| Implement User Registration (Sign Up) | High | **Sprint 3 – Implementation & Security** | Create `User` model, form, and route to allow a new user to register. (US-301) |
| Implement User Login/Logout | High | **Sprint 3 – Implementation & Security** | Set up `Flask-Login` and the routes for secure session management. (US-301, US-302) |
| **Refactor:** Secure Routes & Task Filter by User | Critical | **Sprint 3 – Implementation & Security** | Apply `@login_required` to all routes and scope every Task query to the logged-in user. (US-303, US-102) |
| Conduct Accessibility Audit & Fixes | High | **Sprint 3 – Implementation & Security** | Validate forms, colors, and keyboard navigation for WCAG 2.1 AA; fix any blockers before demo (US-105, US-205). |
| Implement Panic Meter Logic & Display | Critical | **Sprint 3 – Implementation & Security** | Code the weighted score calculation (US-203) and implement the Green/Yellow/Red indicator using Tailwind CSS. |
| Implement Progress Bar Logic & Display | High | **Sprint 3 – Implementation & Security** | Calculate and visually represent percentage of completed tasks (US-202). |
| Implement Countdown Timer | High | **Sprint 3 – Implementation & Security** | Display "X days left" or "Overdue by X days" with reusable helper logic (US-201). |
| Implement Task Categories & Filtering | Medium | **Sprint 3 – Implementation & Security** | Add `Category` model, CRUD UI, and dashboard filters (US-204). |
| Implement Calendar View | Medium | **Sprint 3 – Implementation & Security** | Render a monthly calendar showing task due dates using a lightweight JS lib (US-206). |
| Implement Data Export (CSV/JSON) | Medium | **Sprint 3 – Implementation & Security** | Allow users to download tasks and panic meter history for backup/reporting (US-401). |
| Build Admin Dashboard & Metrics | Medium | **Sprint 3 – Implementation & Security** | Add admin-only overview of registrations, completion rates, and panic levels (US-402). |
| Write Integration Tests for Authentication | High | **Sprint 4 – Testing, Hardening, Docs & Demo** | Test login success/failure, unauthorized route access, and Task isolation (IT-301.x). |
| Write Unit Tests for Panic Meter Logic | High | **Sprint 4 – Testing, Hardening, Docs & Demo** | Cover all thresholds and weighting scenarios with `pytest` (UT-203.x). |
| Execute Load/Stress Testing & Performance Hardening | High | **Sprint 4 – Testing, Hardening, Docs & Demo** | Run profiling/load tests, tune DB queries, and verify concurrency (HT-401). |
| Conduct Security Regression & Pen Test Fixes | Critical | **Sprint 4 – Testing, Hardening, Docs & Demo** | Re-test auth/session edges, remediate OWASP findings, and re-verify SSO (SEC-402). |
| Draft User Manual (`docs/user_manual.md`) | Medium | **Sprint 4 – Testing, Hardening, Docs & Demo** | Build an end-user getting started guide with screenshots. |
| Record Final Demo Video (`docs/demo.mp4`) | High | **Sprint 4 – Testing, Hardening, Docs & Demo** | 2-4 minute walkthrough demonstrating all user stories. |
| Build Automated Regression Suite in CI | High | **Sprint 4 – Testing, Hardening, Docs & Demo** | Expand CI to run smoke/integration suites on every merge and block regressions (QA-401). |
| Expand API Contract Tests & Monitoring | Medium | **Sprint 4 – Testing, Hardening, Docs & Demo** | Add schema validation, contract tests, and uptime monitors for all REST endpoints (API-402). |
| Polish UI & Resolve Bug Bash Findings | Medium | **Sprint 4 – Testing, Hardening, Docs & Demo** | Run a team bug bash, triage UX polish items, and finalize responsive layouts (UI-403). |
| Publish Deployment Runbook & DR Plan | Medium | **Sprint 4 – Testing, Hardening, Docs & Demo** | Document prod deploy/rollback steps plus disaster recovery tabletop test results (DOC-404). |
| Define Mobile App UX & Navigation | Medium | **Sprint 5 – Mobile App MVP** | Wireframe key flows (dashboard, panic meter, tasks) for the mobile client (US-501). |
| Build Mobile App MVP | High | **Sprint 5 – Mobile App MVP** | Implement React Native/Flutter app with login, dashboard, panic meter, and task CRUD (US-502). |
| Implement Mobile Sync API & Offline Support | Medium | **Sprint 5 – Mobile App MVP** | Extend backend API, refresh tokens, and offline cache strategy for the mobile app (US-503). |
| Implement Push Notifications & Reminders | Medium | **Sprint 5 – Mobile App MVP** | Hook into native notification APIs for due-date reminders and panic alerts (US-504). |
| Build Mobile Settings & Profile Management | Medium | **Sprint 5 – Mobile App MVP** | Allow editing profile data, notification prefs, and panic thresholds directly in the app (US-505). |
| Implement Native Panic Meter Visualizations | High | **Sprint 5 – Mobile App MVP** | Create performant charts/animations optimized for iOS/Android (US-506). |
| Add In-App Task Attachments & Media Capture | Medium | **Sprint 5 – Mobile App MVP** | Allow attaching photos/audio to tasks using device camera/mic APIs (US-507). |
| Instrument Mobile Analytics & Crash Reporting | Medium | **Sprint 5 – Mobile App MVP** | Integrate analytics + crash tooling (e.g., Firebase, Sentry) with dashboards (US-508). |
| Conduct Mobile Accessibility & Usability Testing | Medium | **Sprint 5 – Mobile App MVP** | Validate VoiceOver/TalkBack, touch targets, and gather usability study feedback (US-509). |
| Run Closed Beta & Feedback Loop | High | **Sprint 5 – Mobile App MVP** | Ship builds via TestFlight/Play Internal Track and triage feedback/issues (US-510). |
| Publish Mobile Deployment & Support Playbook | Medium | **Sprint 5 – Mobile App MVP** | Document store submission steps, support SLAs, and escalation checklist (DOC-505). |
| Implement AI Task Coach | High | **Sprint 6 – AI Features & Final Deployment** | Integrate LLM-backed suggestions for prioritizing and breaking down tasks (US-601). |
| Build AI Panic Forecasting & Insights | Medium | **Sprint 6 – AI Features & Final Deployment** | Use historical data to forecast panic scores and surface insights (US-602). |
| Finalize Production Deployment & Observability | High | **Sprint 6 – AI Features & Final Deployment** | Harden CI/CD, infrastructure-as-code, monitoring, and alerts for launch (DEP-601). |
| Stand Up AI Inference Microservice & Gateway | High | **Sprint 6 – AI Features & Final Deployment** | Deploy scalable inference service with API gateway + autoscaling policies (AI-603). |
| Implement Prompt Safeguards & Content Filters | Critical | **Sprint 6 – AI Features & Final Deployment** | Add safety rails, rate limits, and filtering to prevent harmful responses (AI-604). |
| Build AI Feedback Capture & Labeling Loop | Medium | **Sprint 6 – AI Features & Final Deployment** | Collect user feedback on AI suggestions and route to labeling pipeline (AI-605). |
| Conduct AI Explainability & Bias Review | Medium | **Sprint 6 – AI Features & Final Deployment** | Document model rationale, evaluate bias metrics, and publish transparency notes (AI-606). |
| Complete Compliance & Security Sign-Off | High | **Sprint 6 – AI Features & Final Deployment** | Run final SOC/OWASP checks, legal review, and privacy impact assessment (SEC-601). |
| Execute Chaos/Resilience & Failover Testing | High | **Sprint 6 – AI Features & Final Deployment** | Validate multi-region failover, chaos experiments, and RTO/RPO targets (OPS-601). |
| Optimize Autoscaling & Cost Guardrails | Medium | **Sprint 6 – AI Features & Final Deployment** | Fine-tune infra sizing, budgets, and alerts before launch (COST-601). |
| Deliver Go-Live Playbook & Owner Training | Medium | **Sprint 6 – AI Features & Final Deployment** | Document go-live checklist and train on-call + support engineers (DOC-606). |
| Expand AI Personalization & Feedback Loop | Medium | **Sprint 7 – Continuation of Sprint 6** | Improve AI recommendations based on user feedback loops and telemetry (US-701). |
| Post-Launch Monitoring & Optimization | Medium | **Sprint 7 – Continuation of Sprint 6** | Iterate on AI features, triage backlog, and optimize cloud spend/latency (OPS-701). |
| Implement In-App AI Feedback Widget | Medium | **Sprint 7 – Continuation of Sprint 6** | Surface lightweight widget for users to rate AI suggestions/context (AI-701). |
| Automate AI Model Retraining Pipeline | High | **Sprint 7 – Continuation of Sprint 6** | Schedule retrains, evaluate metrics, and promote models safely (AI-702). |
| Launch A/B Tests for AI Guidance Copy | Medium | **Sprint 7 – Continuation of Sprint 6** | Experiment with prompt framing/copy to improve engagement (EXP-701). |
| Build AI Adoption & Success Dashboard | Medium | **Sprint 7 – Continuation of Sprint 6** | Visualize usage, sentiment, and performance KPIs for leadership (AN-701). |
| Optimize Cloud Cost & Performance Tuning | Medium | **Sprint 7 – Continuation of Sprint 6** | Right-size AI infra, negotiate credits, and update autoscaling policies (OPS-702). |
| Host Customer Advisory Sessions | Medium | **Sprint 7 – Continuation of Sprint 6** | Meet with pilot users to review AI roadmap and gather qualitative insights (CX-701). |
| Plan Next-Phase AI Backlog & Roadmap | Medium | **Sprint 7 – Continuation of Sprint 6** | Groom backlog, define epics for next quarter, and align stakeholders (PLAN-701). |
| Conduct Post-Launch Retrospective & Process Improvements | Medium | **Sprint 7 – Continuation of Sprint 6** | Facilitate retro, capture lessons, and implement action items (RETRO-701). |
| Finalize Support & Maintenance Handoff Docs | Medium | **Sprint 7 – Continuation of Sprint 6** | Ensure runbooks, SLAs, and escalation paths are ready for steady-state ops (DOC-701). |

### Future/Stretch Investigation (Post-MVP)

| Title | Priority | Notes/Context |
|:---|:---|:---|
| Investigate Syllabus File Upload | Low | Research libraries for storing file metadata and handling basic uploads (charter option). |
| Implement Email Reminders | Low | Research Flask-Mail integration for sending reminders based on Due Date. |
| **Improve Panic Meter Curve** | Low | Investigate using a non-linear function (like a logistic curve) for more accurate "panic" representation, instead of the current linear weighted score. |
