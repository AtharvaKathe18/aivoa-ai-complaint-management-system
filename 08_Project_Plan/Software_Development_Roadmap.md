# Software Development Roadmap

> AIVOA — AI-Powered Customer Complaint Management System  
> Version 1.0.0 · Last Updated: 2026-08-02

---

## Overview

This roadmap defines the end-to-end software development lifecycle for the AIVOA
pharmaceutical complaint management platform. Development is organized into six
phases—Research, Architecture, Implementation, Testing, Documentation, and Demo
Preparation—each broken into milestones with clearly defined objectives,
deliverables, dependencies, testing strategies, and completion criteria.

The roadmap aligns with the existing [Work Breakdown Structure](Work_Breakdown_Structure.md)
and [Milestones and Timeline](Milestones_and_Timeline.md), expanding the five
high-level milestones (M1–M5) into granular, trackable development units.

---

## Phase 1 — Research

> **Goal:** Understand the pharmaceutical QMS domain, regulatory obligations,
complaint-handling best practices, and produce validated research artifacts that
inform downstream architecture and implementation decisions.

### Milestone R1 — Scope Baseline & Requirements Consolidation
| Field | Content |
|---|---|
| **Objectives** | Consolidate all functional and non-functional requirements from the assignment documents; identify in-scope vs. out-of-scope features; define acceptance criteria |
| **Deliverables** | `01_Assignment/Scope_and_Objectives.md`, `01_Assignment/Functional_Requirements.md`, `01_Assignment/Non_Functional_Requirements.md`, `01_Assignment/Deliverables.md`, `01_Assignment/Deliverables_and_Acceptance.md`, `01_Assignment/Success_Criteria.md` |
| **Dependencies** | None |
| **Testing** | Internal peer review of requirement documents (FR-01 through FR-10 mapped one-to-one); traceability matrix verified |
| **Completion Criteria** | All FR and NFR IDs are documented; acceptance criteria for each feature are defined; scope is signed off |

### Milestone R2 — QMS Research & Regulatory Alignment
| Field | Content |
|---|---|
| **Objectives** | Document pharmaceutical knowledge, regulatory framework (FDA 21 CFR Part 11, EU Annex 11, GDPR), validation expectations, and complaint-handling best practices |
| **Deliverables** | `02_QMS_Research/Regulatory_Framework.md`, `02_QMS_Research/Pharma_Knowledge_for_Software.md`, `02_QMS_Research/Complaint_Handling_Best_Practices.md`, `02_QMS_Research/Validation_and_Compliance_Checklist.md` |
| **Dependencies** | R1 (Scope Baseline) |
| **Testing** | Cross-check validation checklist against FR/NFR; verify 21 CFR Part 11 requirements are addressed (audit trail, signatures, data retention) |
| **Completion Criteria** | Validation checklist items are mapped to implementation features; regulatory requirements are traceable to system design |

---

## Phase 2 — Architecture

> **Goal:** Establish the technical foundation: UI/UX design, AI agent workflow
specification, database schema, API contracts, and security model.

### Milestone A1 — UX and Information Architecture Definition
| Field | Content |
|---|---|
| **Objectives** | Define user personas, journey maps, information architecture, component inventory, and wireframe notes; finalize the state strategy (Redux Toolkit) |
| **Deliverables** | `03_UI_References/Persona_and_User_Journeys.md`, `03_UI_References/Information_Architecture.md`, `03_UI_References/React_Component_Inventory.md`, `03_UI_References/Wireframe_Notes.md`, `03_UI_References/Screenshot_UI_UX_Analysis.md` |
| **Dependencies** | R1 |
| **Testing** | Persona journey maps aligned with FR-01 through FR-10; component inventory covers all UI screens |
| **Completion Criteria** | Each functional requirement maps to a UI screen/component; journey maps describe end-to-end flow including AI Copilot correction pathway |

### Milestone A2 — AI Workflow Specification (LangGraph)
| Field | Content |
|---|---|
| **Objectives** | Specify the 10-agent LangGraph pipeline (User Input → PDF Processing → Extraction → Validation → Risk → Summary → Duplicates → CAPA → Root Cause → Corrections); define prompt strategy, model selection (Groq/gemma2-9b-it), and human-in-the-loop controls |
| **Deliverables** | `04_AI_Workflow/Complete_AI_Agent_Workflow_Design.md`, `04_AI_Workflow/Model_and_Prompt_Strategy.md`, `04_AI_Workflow/AI_Use_Cases.md`, `04_AI_Workflow/Human_in_the_Loop_and_Risk_Controls.md`, `backend/app/services/workflow.py` |
| **Dependencies** | R2 (Regulatory Alignment), R1 |
| **Testing** | 10-agent diagram validated against domain model; stub/fallback behavior defined for offline mode |
| **Completion Criteria** | Every AI stage has a defined agent name, input/output schema, confidence metric, and human review gate; Human-in-the-Loop controls are documented |

### Milestone A3 — Database & Schema Design
| Field | Content |
|---|---|
| **Objectives** | Define PostgreSQL entity model with 6 tables (users, complaints, attachments, risk_assessments, ai_logs, audit_logs); establish data dictionary, retention policy, and audit requirements |
| **Deliverables** | `05_Database/Domain_Model_and_Entities.md`, `05_Database/PostgreSQL_Schema_Design.md`, `05_Database/Data_Dictionary_Template.md`, `05_Database/Retention_and_Audit_Requirements.md`, `backend/alembic/versions/20260801_000000_initial_aivoa_schema.py`, all `backend/app/models/*.py` files |
| **Dependencies** | A2 (AI Workflow) |
| **Testing** | Schema reviewed against data dictionary; audit trail tables cover 21 CFR Part 11 requirements; retention policy verified |
| **Completion Criteria** | All entity relationships are documented with foreign keys; audit and AI log tables capture sufficient traceability; migration script creates all tables with indexes |

### Milestone A4 — API Contract & Security Specification
| Field | Content |
|---|---|
| **Objectives** | Define all REST API endpoints with request/response contracts; establish security, access control, and input validation rules; configure CORS and rate limiting |
| **Deliverables** | `06_API/Complete_REST_API_Design.md`, `06_API/API_Catalog.md`, `06_API/Request_Response_Contracts.md`, `06_API/Security_and_Access_Control.md`, `backend/app/routers/complaints.py`, `backend/app/routers/health.py`, `backend/app/schemas/complaint.py` |
| **Dependencies** | A2 (AI Workflow), A3 (Database) |
| **Testing** | API contract validated against OpenAPI/Swagger; all workflow endpoints covered; security controls documented |
| **Completion Criteria** | Every workflow agent has a corresponding API endpoint; contracts specify validation errors, response shapes, and HTTP status codes |

---

## Phase 3 — Implementation

> **Goal:** Build the full-stack application: backend API, AI workflow engine, and
> frontend UI, with sample data and optional enhancements.

### Milestone I1 — Project Setup & Backend Scaffolding
| Field | Content |
|---|---|
| **Objectives** | Initialize backend project structure; configure environment, database, logging, health endpoint, and CORS middleware |
| **Deliverables** | `backend/app/main.py`, `backend/app/config.py`, `backend/app/database.py`, `backend/app/dependencies.py`, `backend/app/routers/health.py`, `backend/.env.example`, `backend/requirements.txt`, `backend/alembic/env.py` |
| **Dependencies** | A3, A4 |
| **Testing** | `GET /health` returns 200; CORS allows frontend origin; database connects successfully |
| **Completion Criteria** | `uvicorn app.main:app` starts without errors; `/health` responds; `.env` template is complete |

### Milestone I2 — Complaint Persistence Layer
| Field | Content |
|---|---|
| **Objectives** | Implement ORM models, Pydantic schemas, and repository layer for complaint CRUD operations |
| **Deliverables** | `backend/app/models/complaint.py`, `backend/app/models/attachment.py`, `backend/app/models/risk_assessment.py`, `backend/app/models/ai_log.py`, `backend/app/models/audit_log.py`, `backend/app/models/user.py`, `backend/app/models/__init__.py`, `backend/app/schemas/__init__.py`, `backend/app/repositories/complaint_repo.py`, `backend/app/repositories/audit_log_repo.py`, `backend/app/repositories/__init__.py` |
| **Dependencies** | I1 |
| **Testing** | Models create correct table schemas; repository methods execute parameterized queries; UUID primary keys generate correctly |
| **Completion Criteria** | All 6 tables are created by `alembic upgrade head` or `Base.metadata.create_all`; repository `find_duplicates`, `get_by_id`, and save methods are implemented |

### Milestone I3 — AI Workflow Engine (LangGraph)
| Field | Content |
|---|---|
| **Objectives** | Implement the 10-agent complaint processing workflow with deterministic stub fallback; integrate LLM service for chat-based extraction |
| **Deliverables** | `backend/app/services/llm_service.py`, `backend/app/services/workflow.py` |
| **Dependencies** | A2, I2 |
| **Testing** | `run_complaint_workflow()` processes a sample complaint and returns structured fields, risk level, summary, CAPA, and root cause; stub mode produces deterministic output without API key |
| **Completion Criteria** | All 10 agent nodes execute; agent envelopes include confidence, errors, warnings; `apply_corrections_and_regenerate()` re-runs downstream agents |

### Milestone I4 — Complaint API Endpoints
| Field | Content |
|---|---|
| **Objectives** | Implement all complaint CRUD and workflow endpoints (text creation, file upload, extraction, corrections, chat, risk, summary, CAPA, root cause, save, list, history, duplicates) |
| **Deliverables** | Extended `backend/app/routers/complaints.py` with full endpoint set; updated `backend/app/schemas/complaint.py` |
| **Dependencies** | I2, I3 |
| **Testing** | Each endpoint returns expected HTTP status; Swagger UI validates contracts; `/extract` runs the full workflow and returns structured data |
| **Completion Criteria** | All API endpoints from A4 catalog are implemented and tested via Swagger UI; error handling is consistent (422 for validation, 404 for not found, 500 for internal) |

### Milestone I5 — Frontend Scaffolding & Core Layout
| Field | Content |
|---|---|
| **Objectives** | Initialize React 19 + Vite + TypeScript + Tailwind + Redux Toolkit project; implement layout (Navbar, Sidebar, ToastContainer) and routing |
| **Deliverables** | `frontend/package.json`, `frontend/vite.config.ts`, `frontend/tsconfig.json`, `frontend/index.html`, `frontend/.env.example`, `frontend/tailwind.config.cjs`, `frontend/postcss.config.cjs`, `frontend/src/index.css`, `frontend/src/main.tsx`, `frontend/src/App.tsx`, `frontend/src/components/Layout.tsx`, `frontend/src/components/Navbar.tsx`, `frontend/src/components/Sidebar.tsx`, `frontend/src/components/ToastContainer.tsx`, `frontend/src/store/store.ts`, `frontend/src/store/slices/*.ts` (5 slices) |
| **Dependencies** | A1 |
| **Testing** | `npm run dev` launches without errors; routes navigate correctly; sidebar toggles on mobile |
| **Completion Criteria** | App loads, layout renders, routing works for all 4 pages (Dashboard, Complaint, History, Settings); Redux store initializes with all 5 slices |

### Milestone I6 — Complaint Form & File Upload
| Field | Content |
|---|---|
| **Objectives** | Implement the editable complaint form with all QMS fields and the drag-and-drop file upload component |
| **Deliverables** | `frontend/src/components/ComplaintForm.tsx`, `frontend/src/components/UploadComponent.tsx`, `frontend/src/components/StatusBadge.tsx`, `frontend/src/components/Loading.tsx`, `frontend/src/hooks/useFileUpload.ts`, `frontend/src/hooks/useAppDispatch.ts`, `frontend/src/api/client.ts`, `frontend/src/api/complaints.ts`, `frontend/src/types/complaint.ts` |
| **Dependencies** | I4, I5 |
| **Testing** | Form pre-fills from complaint detail API; upload endpoint accepts PDF and text files; file upload shows progress; error messages display for invalid uploads |
| **Completion Criteria** | All 10+ form fields map to backend model columns; upload creates a complaint and navigates to detail page; upload progress bar works |

### Milestone I7 — Customer Complaint Detail Page
| Field | Content |
|---|---|
| **Objectives** | Build the two-column complaint detail page with AI action buttons (Extract, Risk, Summary, CAPA, Root Cause, Save), AI Copilot chat tab, risk card, summary card, CAPA and root cause displays, and duplicate detection panel |
| **Deliverables** | `frontend/src/pages/CustomerComplaint.tsx`, `frontend/src/components/RiskCard.tsx`, `frontend/src/components/SummaryCard.tsx`, `frontend/src/components/AICopilot.tsx`, `frontend/src/pages/Dashboard.tsx`, `frontend/src/pages/ComplaintHistory.tsx`, `frontend/src/pages/Settings.tsx` |
| **Dependencies** | I6 |
| **Testing** | Clicking "Run AI Extraction" populates form fields and AI cards; AI Copilot chat exchanges messages; status badge updates after save |
| **Completion Criteria** | End-to-end flow from complaint creation → AI extraction → form display → risk/summary/CAPA/root-cause display → save works in the browser |

---

## Phase 4 — Testing

> **Goal:** Validate all requirements are met through integration testing,
> edge-case coverage, and acceptance criteria verification.

### Milestone T1 — Integration & Workflow Testing
| Field | Content |
|---|---|
| **Objectives** | Execute end-to-end integration tests across the full complaint workflow; verify AI stub fallback; test PDF and text input paths; validate duplicate detection |
| **Deliverables** | Test results documented in this roadmap; `sample_data/` files used as test fixtures |
| **Dependencies** | I7 |
| **Testing** | 1. Start backend + frontend<br>2. Upload `sample_data/complaint_001.txt`<br>3. Verify extraction populates product=Amoxicillin, batch=AMX240602, defect=discoloration<br>4. Confirm risk=High (discoloration keyword)<br>5. Verify summary narrative contains key facts<br>6. Verify CAPA contains containment/corrective/preventive actions<br>7. Verify root cause is identified<br>8. Click "Save" and verify workflow_status=saved in database |
| **Completion Criteria** | All FR-01 through FR-10 are verified as working end-to-end; the workflow completes without unhandled errors in both stub and live API modes |

### Milestone T2 — Edge Case & Negative Testing
| Field | Content |
|---|---|
| **Objectives** | Test error handling, empty inputs, malformed data, missing fields, and duplicate edge cases |
| **Dependencies** | T1 |
| **Testing** | 1. Submit complaint with empty text → validation error<br>2. Upload non-PDF file → handled gracefully<br>3. Submit text missing batch/lot → extraction blocks with missing_fields warning<br>4. Submit duplicate complaint → duplicate candidates detected<br>5. AI Copilot with ambiguous correction → handles gracefully |
| **Completion Criteria** | All error paths return appropriate HTTP 4xx/5xx codes; UI shows user-friendly error messages; no unhandled exceptions in backend logs |

---

## Phase 5 — Documentation

> **Goal:** Produce comprehensive documentation for developers, QA, and end-users.

### Milestone D1 — Project Documentation
| Field | Content |
|---|---|
| **Objectives** | Create README files, project structure documentation, docs index, and sample data guide |
| **Deliverables** | Root `README.md` (updated), `backend/README.md`, `frontend/README.md`, `docs/README.md`, `sample_data/README.md`, `frontend/README.md` |
| **Dependencies** | I7, T1 |
| **Testing** | Documentation peer review; verify all file paths referenced in docs exist in the project |
| **Completion Criteria** | Root README contains setup instructions for both backend and frontend; backend README documents all API endpoints; frontend README describes component architecture; docs index cross-references all 8 research directories |

### Milestone D2 — API & Schema Documentation
| Field | Content |
|---|---|
| **Objectives** | Ensure Swagger/OpenAPI docs are complete; data dictionary is finalized and traceable to API contracts |
| **Deliverables** | Live Swagger UI at `/docs` and `/redoc`; `05_Database/Data_Dictionary_Template.md` cross-referenced with `06_API/Request_Response_Contracts.md` |
| **Dependencies** | A4, I4 |
| **Testing** | OpenAPI schema exports without errors; all response schemas include examples; data dictionary row count matches table count |
| **Completion Criteria** | Swagger UI displays all endpoints with examples; every API field is traceable to the data dictionary |

---

## Phase 6 — Demo Preparation

> **Goal:** Prepare and validate demo scenarios that cover all core features and
> acceptance criteria, ready for presentation and review.

### Milestone DM1 — Demo Data & Scenarios
| Field | Content |
|---|---|
| **Objectives** | Create synthetic demo data and validate against acceptance criteria; define demo walkthrough script |
| **Deliverables** | `sample_data/complaint_001.txt`, `sample_data/complaint_002.txt`, `07_Demo_Data/Demo_Scenarios.md`, `07_Demo_Data/Synthetic_Complaint_Dataset.md`, `07_Demo_Data/Synthetic_Complaint_Emails.md`, `07_Demo_Data/Synthetic_Complaint_PDF_Texts.md`, `07_Demo_Data/Synthetic_Data_Guidelines.md`, `07_Demo_Data/Data_Privacy_Checklist.md` |
| **Dependencies** | T1, T2 |
| **Testing** | Run complete demo: upload sample → extract → assess risk → generate summary → CAPA → root cause → detect duplicates → save; verify all outputs are meaningful |
| **Completion Criteria** | Demo scenarios pass the acceptance checklist; sample data is privacy-compliant (no real PII); demo data README documents test scenarios |

### Milestone DM2 — Final Review & Handover
| Field | Content |
|---|---|
| **Objectives** | Conduct final review gate: verify all milestones complete, acceptance criteria met, documentation updated, and system ready for handover |
| **Dependencies** | D1, D2, DM1, T2 |
| **Testing** | Final checklist: (1) Backend starts cleanly, (2) Frontend builds, (3) All API endpoints respond, (4) Demo scenario completes end-to-end, (5) Documentation is complete, (6) All 10 TODO items from task tracker are complete |
| **Completion Criteria** | System runs end-to-end from `npm run dev` (frontend) and `uvicorn app.main:app` (backend); demo scenario produces a saved complaint with full audit trail; all deliverables from research through demo are in place |

---

## Milestone Dependency Graph

```mermaid
flowchart TD
    R1["R1: Scope Baseline"] --> R2
    R2["R2: QMS Research"] --> A2
    R1 --> A1
    A1["A1: UX & IA Definition"] --> I5
    A2["A2: AI Workflow Spec"] --> A3
    A2 --> A4
    A3["A3: Database Design"] --> A4
    A3 --> I2
    A4["A4: API & Security Spec"] --> I4
    I1["I1: Project Setup"] --> I2
    I2["I2: Persistence Layer"] --> I3
    I2 --> I4
    I3["I3: AI Workflow Engine"] --> I4
    I4["I4: Complaint API"] --> I6
    I5["I5: Frontend Scaffolding"] --> I6
    I6["I6: Form & Upload"] --> I7
    I7["I7: Detail Page"] --> T1
    T1["T1: Integration Testing"] --> T2
    T1 --> DM1
    T2["T2: Edge Case Testing"] --> DM1
    T1 --> D1
    D1["D1: Project Docs"] --> DM2
    D2["D2: API Docs"] --> DM2
    DM1["DM1: Demo Data"] --> DM2

    style R1 fill:#e0f2fe
    style R2 fill:#e0f2fe
    style A1 fill:#ddeeff
    style A2 fill:#ddeeff
    style A3 fill:#ddeeff
    style A4 fill:#ddeeff
    style I1 fill:#e6f7e6
    style I2 fill:#e6f7e6
    style I3 fill:#e6f7e6
    style I4 fill:#e6f7e6
    style I5 fill:#e6f7e6
    style I6 fill:#e6f7e6
    style I7 fill:#e6f7e6
    style T1 fill:#fff3e6
    style T2 fill:#fff3e6
    style D1 fill:#fdeaa6
    style D2 fill:#fdeaa6
    style DM1 fill:#ffd6e6
    style DM2 fill:#ffd6e6
```

---

## Timeline (Relative)

| Phase | Milestone | Duration | Start (relative) | End (relative) |
|---|---|---|---|---|
| Research | R1 | 3 days | Day 1 | Day 3 |
| Research | R2 | 4 days | Day 4 | Day 7 |
| Architecture | A1 | 3 days | Day 8 | Day 10 |
| Architecture | A2 | 5 days | Day 8 | Day 12 |
| Architecture | A3 | 3 days | Day 13 | Day 15 |
| Architecture | A4 | 4 days | Day 13 | Day 16 |
| Implementation | I1 | 2 days | Day 17 | Day 18 |
| Implementation | I2 | 3 days | Day 19 | Day 21 |
| Implementation | I3 | 4 days | Day 19 | Day 22 |
| Implementation | I4 | 4 days | Day 23 | Day 26 |
| Implementation | I5 | 4 days | Day 23 | Day 26 |
| Implementation | I6 | 3 days | Day 27 | Day 29 |
| Implementation | I7 | 4 days | Day 30 | Day 33 |
| Testing | T1 | 2 days | Day 34 | Day 35 |
| Testing | T2 | 2 days | Day 36 | Day 37 |
| Documentation | D1 | 3 days | Day 34 | Day 36 |
| Documentation | D2 | 2 days | Day 34 | Day 35 |
| Demo | DM1 | 2 days | Day 38 | Day 39 |
| Demo | DM2 | 1 day | Day 40 | Day 40 |

**Total project duration: ~40 days (parallel execution of Architecture and Implementation phases)**

---

## Risk & Mitigation

| Risk | Impact | Mitigation |
|---|---|---|
| Groq API unavailable | Medium | Stub fallback ensures workflow runs without API key; demo works offline |
| LangGraph not installed | Low | Falls back to sequential execution via `_run_sequential()` |
| PostgreSQL not available | Medium | SQLite fallback in `database.py` for local development |
| PDF OCR quality poor | Medium | Text extraction degrades gracefully; user can upload text fallback |
| AI extraction misses critical fields | High | Validation agent blocks downstream; user corrections via Copilot chat |
| UI not loading | High | All API calls have try/catch with graceful error states |

---

## Definition of Done

A phase is complete only when:
1. **All deliverables** are committed and peer-reviewed
2. **All testing** (integration + edge case) passes
3. **Documentation** for the phase is complete
4. **Dependencies** for the next phase are resolved
