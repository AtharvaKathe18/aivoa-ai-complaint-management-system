# PostgreSQL Schema Design

## Purpose
Define a production-ready PostgreSQL schema design for the AIVOA complaint system with focus on:
- Complaints
- Complaint Attachments
- Users
- Audit Logs
- AI Logs
- Risk Assessments
- Relationships
- Indexes
- Future scalability

This is a design document only (no implementation SQL).

## 1) Entity Overview
| Entity | Role in System |
|---|---|
| users | Identity and role information for human actors |
| complaints | Master complaint record and workflow state |
| complaint_attachments | File metadata and attachment linkage for complaint evidence |
| risk_assessments | AI and reviewer risk decisions per complaint |
| ai_logs | AI workflow stage outputs, metadata, and trace artifacts |
| audit_logs | Immutable audit trail of user/system actions |

## 2) Core Table Designs

### 2.1 users
**Purpose:** Store application users who create, review, approve, and edit complaint records.

| Column | Type | Required | Notes |
|---|---|---|---|
| user_id | uuid | Yes | Primary key |
| username | varchar(120) | Yes | Unique login/display handle |
| full_name | varchar(180) | Yes | Human-readable name |
| email | varchar(255) | Yes | Unique contact/login identifier |
| role | varchar(60) | Yes | Example: intake_specialist, qa_investigator, qa_manager, compliance_reviewer |
| is_active | boolean | Yes | Soft access control flag |
| created_at | timestamptz | Yes | Creation timestamp |
| updated_at | timestamptz | Yes | Last update timestamp |

**Constraints**
- Primary key: user_id
- Unique: username, email
- Role check constraint (allowed role set)

---

### 2.2 complaints
**Purpose:** Master complaint record for workflow, structured fields, and final approved state.

| Column | Type | Required | Notes |
|---|---|---|---|
| complaint_id | uuid | Yes | Primary key |
| complaint_number | varchar(40) | Yes | Business identifier (human-facing) |
| complaint_source | varchar(80) | Yes | Example: pharmacy, hospital, distributor, email |
| customer_name | varchar(255) | No | Source organization/person |
| product_name | varchar(255) | Yes | Product under complaint |
| product_strength_grade | varchar(100) | No | Example: 500 mg |
| batch_lot_number | varchar(100) | Yes | Critical traceability key |
| manufacturing_date | date | No | Manufacturing date if known |
| expiry_date | date | No | Expiry date if known |
| affected_quantity | varchar(120) | No | Quantity and unit text |
| issue_category | varchar(120) | Yes | Example: appearance, leakage, labeling |
| defect_summary | text | Yes | Structured complaint narrative |
| severity_level | varchar(20) | No | Initial severity annotation |
| priority_level | varchar(20) | No | Workflow priority |
| workflow_status | varchar(40) | Yes | Example: pending_triage, under_review, ready_to_commit, saved |
| created_by_user_id | uuid | Yes | FK to users |
| assigned_to_user_id | uuid | No | FK to users |
| created_at | timestamptz | Yes | Intake timestamp |
| updated_at | timestamptz | Yes | Last update timestamp |
| committed_at | timestamptz | No | Final save timestamp |

**Constraints**
- Primary key: complaint_id
- Unique: complaint_number
- Foreign keys: created_by_user_id -> users.user_id, assigned_to_user_id -> users.user_id
- Workflow status check constraint

---

### 2.3 complaint_attachments
**Purpose:** Store complaint-linked attachment metadata for uploaded evidence files.

| Column | Type | Required | Notes |
|---|---|---|---|
| attachment_id | uuid | Yes | Primary key |
| complaint_id | uuid | Yes | FK to complaints |
| uploaded_by_user_id | uuid | Yes | FK to users |
| file_name | varchar(255) | Yes | Original file name |
| file_mime_type | varchar(120) | Yes | Example: application/pdf |
| file_size_bytes | bigint | Yes | File size |
| storage_uri | text | Yes | Object/file storage pointer |
| checksum_sha256 | varchar(64) | Yes | Integrity verification |
| attachment_status | varchar(30) | Yes | uploaded, processed, failed |
| uploaded_at | timestamptz | Yes | Upload time |
| processed_at | timestamptz | No | PDF processing completion time |

**Constraints**
- Primary key: attachment_id
- Foreign keys: complaint_id -> complaints.complaint_id, uploaded_by_user_id -> users.user_id
- Check: file_size_bytes > 0

---

### 2.4 risk_assessments
**Purpose:** Capture AI and final reviewer risk decisions for each complaint lifecycle.

| Column | Type | Required | Notes |
|---|---|---|---|
| risk_assessment_id | uuid | Yes | Primary key |
| complaint_id | uuid | Yes | FK to complaints |
| ai_risk_level | varchar(20) | Yes | Low/Medium/High |
| final_risk_level | varchar(20) | No | Reviewer-approved level |
| rationale | text | Yes | AI/reviewer rationale |
| escalation_required | boolean | Yes | Escalation flag |
| assessed_by_user_id | uuid | No | Human assessor (if reviewed) |
| assessment_status | varchar(30) | Yes | ai_generated, reviewed, approved |
| assessed_at | timestamptz | Yes | AI or human assessment timestamp |
| approved_at | timestamptz | No | Final approval timestamp |

**Constraints**
- Primary key: risk_assessment_id
- Foreign keys: complaint_id -> complaints.complaint_id, assessed_by_user_id -> users.user_id
- Check constraints for allowed risk values/status values

---

### 2.5 ai_logs
**Purpose:** Store per-agent AI execution trace, prompts, outputs, confidence, and processing outcomes.

| Column | Type | Required | Notes |
|---|---|---|---|
| ai_log_id | uuid | Yes | Primary key |
| complaint_id | uuid | Yes | FK to complaints |
| attachment_id | uuid | No | FK to complaint_attachments when source is file-driven |
| agent_name | varchar(100) | Yes | Example: complaint_extraction_agent |
| model_provider | varchar(80) | Yes | Example: Groq |
| model_name | varchar(80) | Yes | Example: gemma2-9b-it |
| workflow_version | varchar(40) | Yes | LangGraph workflow version |
| prompt_version | varchar(40) | Yes | Prompt template version |
| input_payload | jsonb | Yes | Normalized agent input |
| output_payload | jsonb | No | Agent output JSON |
| confidence_score | numeric(5,4) | No | 0.0000 to 1.0000 |
| token_usage | jsonb | No | Prompt/completion token counts |
| execution_status | varchar(30) | Yes | success, warning, failed, blocked |
| error_details | jsonb | No | Error payload when failed |
| started_at | timestamptz | Yes | Start time |
| completed_at | timestamptz | No | Completion time |

**Constraints**
- Primary key: ai_log_id
- Foreign keys: complaint_id -> complaints.complaint_id, attachment_id -> complaint_attachments.attachment_id
- Check execution_status allowed values

---

### 2.6 audit_logs
**Purpose:** Immutable audit trail for user actions, AI actions, state changes, and approvals.

| Column | Type | Required | Notes |
|---|---|---|---|
| audit_log_id | uuid | Yes | Primary key |
| complaint_id | uuid | No | FK to complaints when complaint-scoped |
| actor_user_id | uuid | No | FK to users for human actor |
| actor_type | varchar(20) | Yes | user, system, ai_agent |
| action_type | varchar(60) | Yes | created, updated, risk_reviewed, correction_applied, committed |
| entity_type | varchar(60) | Yes | complaints, attachments, risk_assessments, ai_logs |
| entity_id | uuid | No | Target entity identifier |
| previous_value | jsonb | No | Before snapshot/delta |
| new_value | jsonb | No | After snapshot/delta |
| change_reason | text | No | Required for critical edits |
| request_id | varchar(80) | No | Trace request correlation |
| created_at | timestamptz | Yes | Event timestamp |

**Constraints**
- Primary key: audit_log_id
- Foreign keys: complaint_id -> complaints.complaint_id, actor_user_id -> users.user_id
- Append-only policy (application-level and DB policy)

## 3) Relationships

### ER Relationship Map
```mermaid
erDiagram
  users ||--o{ complaints : creates_or_assigned
  users ||--o{ complaint_attachments : uploads
  users ||--o{ risk_assessments : reviews
  users ||--o{ audit_logs : acts

  complaints ||--o{ complaint_attachments : has
  complaints ||--o{ risk_assessments : has
  complaints ||--o{ ai_logs : has
  complaints ||--o{ audit_logs : emits

  complaint_attachments ||--o{ ai_logs : source_for
```

### Cardinality Summary
| Parent | Child | Cardinality |
|---|---|---|
| users | complaints | 1 to many |
| complaints | complaint_attachments | 1 to many |
| complaints | risk_assessments | 1 to many |
| complaints | ai_logs | 1 to many |
| complaints | audit_logs | 1 to many |
| complaint_attachments | ai_logs | 1 to many |

## 4) Index Strategy

### Primary/Unique Indexes
- PK index on each table primary key.
- Unique index on complaints.complaint_number.
- Unique indexes on users.username and users.email.

### Operational Query Indexes
| Table | Index Columns | Purpose |
|---|---|---|
| complaints | workflow_status, updated_at desc | Queue and triage views |
| complaints | batch_lot_number | Batch-based search and duplicate workflows |
| complaints | product_name, issue_category | Product/issue filtering |
| complaints | created_at desc | Recent complaint listing |
| complaint_attachments | complaint_id, uploaded_at desc | Attachment timeline per complaint |
| risk_assessments | complaint_id, assessed_at desc | Latest risk lookup |
| ai_logs | complaint_id, started_at desc | Complaint AI timeline |
| ai_logs | agent_name, execution_status, started_at desc | Agent health monitoring |
| audit_logs | complaint_id, created_at desc | Full audit trail by complaint |
| audit_logs | actor_user_id, created_at desc | User activity trace |

### JSONB and Search Indexes
| Table | Index Type | Target | Purpose |
|---|---|---|---|
| ai_logs | GIN | input_payload, output_payload | Search nested AI attributes |
| audit_logs | GIN | previous_value, new_value | Query change deltas |
| complaints | trigram/full-text index | defect_summary | Free-text complaint search |

## 5) Data Integrity and Lifecycle Rules
| Rule | Design Decision |
|---|---|
| Critical field edits | Must generate audit log with reason |
| Risk approval | final_risk_level not set without reviewed/approved status |
| Save readiness | complaint cannot transition to saved if required fields missing |
| AI traceability | every AI stage writes one ai_logs record |
| Attachment integrity | checksum required for every uploaded file |

## 6) Future Scalability Design

### 6.1 Volume Growth
| Growth Concern | Scalability Pattern |
|---|---|
| High complaint volume | Partition complaints, ai_logs, and audit_logs by month/quarter on created_at |
| Heavy AI payload size | Store large prompt/output blobs in object storage and keep pointer in ai_logs |
| Increasing attachment size | External object storage with URI + checksum in DB |

### 6.2 Performance Scalability
| Concern | Strategy |
|---|---|
| Dashboard latency | Materialized views for queue summaries and risk distribution |
| Duplicate detection prep | Precomputed normalized text vectors in auxiliary table |
| Audit queries at scale | Time-based partitioning + targeted covering indexes |

### 6.3 Multi-Tenant/Plant Expansion
| Concern | Strategy |
|---|---|
| Multiple manufacturing sites | Add site_id/tenant_id to complaints and child tables |
| Data isolation | Use row-level security or schema-per-tenant model |
| Regional retention variance | Policy-driven archival jobs by site/region |

### 6.4 Reliability and Operations
| Concern | Strategy |
|---|---|
| Incident recovery | Point-in-time recovery and tested backup restore procedures |
| Write contention | Optimistic locking/version columns on complaints |
| Immutable logs | Write-once policy for audit_logs and AI logs |

## 7) Recommended Read Models (Optional, Non-Core)
| Read Model | Source Tables | Use Case |
|---|---|---|
| complaint_overview_view | complaints + latest risk_assessments | Queue and detail cards |
| complaint_ai_timeline_view | ai_logs | AI stage trace UI |
| complaint_audit_timeline_view | audit_logs | Compliance review UI |

## 8) Mapping to Requested Scope
| Requested Item | Covered In This Design |
|---|---|
| Complaints | complaints table |
| Complaint Attachments | complaint_attachments table |
| Users | users table |
| Audit Logs | audit_logs table |
| AI Logs | ai_logs table |
| Risk Assessments | risk_assessments table |
| Relationships | ER map + cardinality summary |
| Indexes | Primary, operational, JSONB, and search index sections |
| Future scalability | Volume, performance, multi-tenant, reliability sections |
