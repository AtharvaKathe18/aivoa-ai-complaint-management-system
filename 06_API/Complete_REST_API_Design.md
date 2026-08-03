# Complete REST API Design

## Purpose
Define the full REST API surface for the AIVOA complaint system with endpoint-level specifications for:
- Request
- Response
- Validation
- Error Codes
- Authentication

This is a design document only (no implementation code).

## API Conventions
| Item | Design |
|---|---|
| Base path | /api/v1 |
| Content type | application/json |
| Auth scheme | Bearer token |
| Time format | ISO-8601 UTC |
| ID format | UUID for internal IDs, readable complaint_number for business display |

## Standard Authentication Model
| Role | Typical Permissions |
|---|---|
| intake_specialist | create complaint, upload evidence, run extraction |
| qa_investigator | validate fields, run risk/summary/duplicates/CAPA, apply corrections |
| qa_manager | approve high-risk outcomes and final save |
| compliance_reviewer | read complaints, read history, read logs |

## Standard Error Model
| HTTP Code | Meaning | Typical Trigger |
|---|---|---|
| 400 | Bad Request | malformed JSON, invalid field format |
| 401 | Unauthorized | missing/invalid token |
| 403 | Forbidden | user role not allowed for endpoint |
| 404 | Not Found | complaint or attachment not found |
| 409 | Conflict | invalid workflow transition, stale draft |
| 422 | Unprocessable Entity | validation failed on required business fields |
| 429 | Too Many Requests | request throttling triggered |
| 500 | Internal Server Error | unexpected server failure |
| 503 | Service Unavailable | AI provider or dependent service unavailable |

## Endpoint Inventory
| Group | Endpoints |
|---|---|
| Intake | POST /complaints, POST /complaints/{complaint_id}/upload |
| AI Workflow | POST /complaints/{complaint_id}/extract, POST /complaints/{complaint_id}/validate, POST /complaints/{complaint_id}/risk, POST /complaints/{complaint_id}/summary, POST /complaints/{complaint_id}/duplicates, POST /complaints/{complaint_id}/capa |
| Human Review | POST /complaints/{complaint_id}/corrections |
| Persistence | POST /complaints/{complaint_id}/save |
| Query | GET /complaints, GET /complaints/{complaint_id}, GET /complaints/{complaint_id}/history, GET /history |
| Evidence and Logs | GET /complaints/{complaint_id}/attachments, GET /complaints/{complaint_id}/ai-logs |

---

## 1) POST /api/v1/complaints
### Purpose
Create a complaint draft from direct text intake metadata.

### Request
```json
{
  "complaint_source": "Pharmacy",
  "customer_name": "Apollo Pharmacy",
  "complaint_text": "Discolored capsules reported in Amoxicillin 500 mg batch AMX240602"
}
```

### Response
```json
{
  "complaint_id": "d2f3e9d2-79ef-4e08-8fa9-7f9b9e45f0a1",
  "complaint_number": "CMP-2026-0018",
  "workflow_status": "pending_triage",
  "created_at": "2026-08-02T10:11:00Z"
}
```

### Validation
- complaint_source required.
- complaint_text required if no file upload has occurred yet.
- complaint_text minimum non-whitespace length enforced.

### Error Codes
- 400 malformed JSON.
- 422 missing complaint_source or complaint_text.
- 401 invalid token.
- 403 role not allowed.

### Authentication
- Bearer token required.
- Allowed roles: intake_specialist, qa_investigator.

---

## 2) POST /api/v1/complaints/{complaint_id}/upload
### Purpose
Attach complaint evidence file (PDF) to an existing complaint draft.

### Request
```json
{
  "file_name": "complaint_2026_07_22.pdf",
  "file_mime_type": "application/pdf",
  "storage_uri": "s3://complaints/2026/07/complaint_2026_07_22.pdf",
  "checksum_sha256": "9c6f...d4a2",
  "file_size_bytes": 243188
}
```

### Response
```json
{
  "attachment_id": "13b06914-e520-4e82-8d5e-1f28aeb3f5ff",
  "complaint_id": "d2f3e9d2-79ef-4e08-8fa9-7f9b9e45f0a1",
  "attachment_status": "uploaded",
  "uploaded_at": "2026-08-02T10:12:14Z"
}
```

### Validation
- complaint_id must exist and not be finalized.
- file_mime_type must be application/pdf.
- file_size_bytes positive and below configured limit.
- checksum_sha256 required.

### Error Codes
- 404 complaint not found.
- 409 complaint already finalized.
- 422 unsupported file type or invalid metadata.
- 401/403 auth failures.

### Authentication
- Bearer token required.
- Allowed roles: intake_specialist, qa_investigator.

---

## 3) POST /api/v1/complaints/{complaint_id}/extract
### Purpose
Run AI complaint extraction from complaint text and/or attachment text.

### Request
```json
{
  "input_mode": "auto",
  "use_attachments": true,
  "use_complaint_text": true
}
```

### Response
```json
{
  "ai_run_id": "AIRUN-331",
  "workflow_stage": "extract",
  "extracted_fields": {
    "product_name": "Amoxicillin Capsules",
    "product_strength_grade": "500 mg",
    "batch_lot_number": "AMX240602",
    "defect_summary": "Discolored capsules"
  },
  "field_confidence": {
    "batch_lot_number": 0.72
  },
  "warnings": ["Batch number confidence low"]
}
```

### Validation
- complaint must exist.
- at least one source present: complaint_text or valid attachment.
- extraction cannot run after save unless reopened.

### Error Codes
- 404 complaint not found.
- 409 invalid workflow status.
- 422 no extractable source found.
- 503 AI service unavailable.

### Authentication
- Bearer token required.
- Allowed roles: intake_specialist, qa_investigator.

---

## 4) POST /api/v1/complaints/{complaint_id}/validate
### Purpose
Validate extracted fields for required presence, format, and internal consistency.

### Request
```json
{
  "validation_mode": "strict",
  "required_fields": [
    "product_name",
    "batch_lot_number",
    "defect_summary"
  ]
}
```

### Response
```json
{
  "workflow_stage": "validate",
  "is_valid": true,
  "blocking_issues": [],
  "non_blocking_issues": [
    "expiry_date missing"
  ],
  "normalized_fields": {
    "batch_lot_number": "AMX240602"
  }
}
```

### Validation
- validate request accepted only after extraction run exists.
- required_fields list cannot be empty in strict mode.

### Error Codes
- 409 extraction not completed.
- 422 invalid validation_mode or malformed required_fields.
- 401/403 auth failures.

### Authentication
- Bearer token required.
- Allowed roles: qa_investigator, qa_manager.

---

## 5) POST /api/v1/complaints/{complaint_id}/risk
### Purpose
Generate AI risk classification and rationale.

### Request
```json
{
  "classification_scale": "low_medium_high",
  "include_escalation": true
}
```

### Response
```json
{
  "workflow_stage": "risk",
  "ai_risk_level": "High",
  "rationale": "Potential product quality defect with patient impact signal",
  "escalation_required": true,
  "risk_factors": ["discoloration", "pharmacy source"]
}
```

### Validation
- validation stage must pass before risk run.
- classification_scale must match supported value set.

### Error Codes
- 409 validation not passed.
- 422 unsupported classification scale.
- 503 AI unavailable.

### Authentication
- Bearer token required.
- Allowed roles: qa_investigator, qa_manager.

---

## 6) POST /api/v1/complaints/{complaint_id}/summary
### Purpose
Generate structured complaint summary from validated fields and risk output.

### Request
```json
{
  "summary_style": "regulatory_concise"
}
```

### Response
```json
{
  "workflow_stage": "summary",
  "summary_text": "Apollo Pharmacy reported discolored Amoxicillin 500 mg capsules in batch AMX240602. AI risk is High and escalation is recommended.",
  "key_facts": {
    "product": "Amoxicillin Capsules 500 mg",
    "batch": "AMX240602",
    "issue": "Discoloration"
  }
}
```

### Validation
- risk output must exist.
- summary_style must be from supported list.

### Error Codes
- 409 risk not completed.
- 422 unsupported summary style.
- 503 AI unavailable.

### Authentication
- Bearer token required.
- Allowed roles: qa_investigator, qa_manager, compliance_reviewer.

---

## 7) POST /api/v1/complaints/{complaint_id}/duplicates
### Purpose
Run duplicate complaint detection against historical complaint corpus.

### Request
```json
{
  "top_k": 5,
  "min_similarity": 0.7
}
```

### Response
```json
{
  "workflow_stage": "duplicates",
  "has_likely_duplicate": true,
  "matches": [
    {
      "complaint_id": "CMP-2026-0004",
      "similarity_score": 0.88,
      "reason": "same product, similar defect text, overlapping batch pattern"
    }
  ]
}
```

### Validation
- top_k within allowed limits.
- min_similarity between 0 and 1.
- validated complaint fields must exist.

### Error Codes
- 422 invalid top_k or min_similarity.
- 409 validation not completed.
- 503 retrieval/index service unavailable.

### Authentication
- Bearer token required.
- Allowed roles: qa_investigator, qa_manager.

---

## 8) POST /api/v1/complaints/{complaint_id}/capa
### Purpose
Generate CAPA recommendations based on validated complaint + risk + duplicate context.

### Request
```json
{
  "include_categories": ["containment", "corrective", "preventive"]
}
```

### Response
```json
{
  "workflow_stage": "capa",
  "recommendations": {
    "containment": ["Hold affected batch pending QA disposition"],
    "corrective": ["Inspect packaging and storage records for the batch"],
    "preventive": ["Increase monitoring for similar product complaints"]
  }
}
```

### Validation
- risk and duplicate outputs must exist.
- include_categories values must be supported.

### Error Codes
- 409 prerequisite workflow stages missing.
- 422 unsupported CAPA category request.
- 503 AI service unavailable.

### Authentication
- Bearer token required.
- Allowed roles: qa_investigator, qa_manager.

---

## 9) POST /api/v1/complaints/{complaint_id}/corrections
### Purpose
Apply user corrections to fields and trigger dependent recomputation flags.

### Request
```json
{
  "changes": [
    {
      "field": "batch_lot_number",
      "new_value": "BMX240602",
      "reason": "Corrected from source PDF"
    },
    {
      "field": "affected_quantity",
      "new_value": "48 capsules",
      "reason": "Customer clarified count"
    }
  ]
}
```

### Response
```json
{
  "workflow_stage": "corrections",
  "applied": true,
  "updated_fields": ["batch_lot_number", "affected_quantity"],
  "regeneration_required": ["risk", "summary", "duplicates", "capa"]
}
```

### Validation
- each change requires field, new_value, reason.
- critical field edits require non-empty reason.
- field names must be editable in current workflow status.

### Error Codes
- 422 malformed change payload or forbidden field edit.
- 409 edit attempted after complaint saved.
- 404 complaint not found.

### Authentication
- Bearer token required.
- Allowed roles: intake_specialist (limited fields), qa_investigator, qa_manager.

---

## 10) POST /api/v1/complaints/{complaint_id}/save
### Purpose
Persist final reviewed complaint and linked artifacts.

### Request
```json
{
  "final_risk_level": "High",
  "selected_capa": [
    "Hold affected batch pending QA disposition",
    "Inspect packaging and storage records"
  ],
  "approval_note": "Reviewed and approved for commit"
}
```

### Response
```json
{
  "complaint_id": "d2f3e9d2-79ef-4e08-8fa9-7f9b9e45f0a1",
  "complaint_number": "CMP-2026-0018",
  "workflow_status": "saved",
  "saved_at": "2026-08-02T10:29:21Z"
}
```

### Validation
- required fields complete.
- risk and summary must exist.
- high-risk complaints require qa_manager approval.
- final_risk_level allowed values only.

### Error Codes
- 409 prerequisites missing or invalid status transition.
- 422 invalid final payload.
- 403 insufficient role for high-risk save.

### Authentication
- Bearer token required.
- Allowed roles: qa_investigator (non-high-risk), qa_manager (all).

---

## 11) GET /api/v1/complaints
### Purpose
List complaints with filters for queue and operations.

### Request
- Query parameters (optional):
  - status
  - risk
  - source
  - batch_lot_number
  - from_date
  - to_date
  - page
  - page_size

### Response
```json
{
  "items": [
    {
      "complaint_id": "d2f3e9d2-79ef-4e08-8fa9-7f9b9e45f0a1",
      "complaint_number": "CMP-2026-0018",
      "product_name": "Amoxicillin Capsules",
      "batch_lot_number": "AMX240602",
      "workflow_status": "under_review",
      "final_risk_level": "High",
      "updated_at": "2026-08-02T10:25:00Z"
    }
  ],
  "page": 1,
  "page_size": 20,
  "total": 153
}
```

### Validation
- page and page_size bounds enforced.
- date filters must be valid date formats.
- risk/status filters restricted to supported enums.

### Error Codes
- 422 invalid query parameters.
- 401/403 auth failures.

### Authentication
- Bearer token required.
- Allowed roles: intake_specialist, qa_investigator, qa_manager, compliance_reviewer.

---

## 12) GET /api/v1/complaints/{complaint_id}
### Purpose
Fetch complete complaint detail view.

### Request
- Path parameter: complaint_id

### Response
```json
{
  "complaint": {
    "complaint_id": "d2f3e9d2-79ef-4e08-8fa9-7f9b9e45f0a1",
    "complaint_number": "CMP-2026-0018",
    "workflow_status": "under_review"
  },
  "latest_risk": {
    "ai_risk_level": "High",
    "final_risk_level": "High"
  },
  "latest_summary": {
    "summary_text": "..."
  }
}
```

### Validation
- complaint_id must be valid UUID format.
- complaint must exist.

### Error Codes
- 404 complaint not found.
- 422 invalid complaint_id format.
- 401/403 auth failures.

### Authentication
- Bearer token required.
- Allowed roles: intake_specialist, qa_investigator, qa_manager, compliance_reviewer.

---

## 13) GET /api/v1/complaints/{complaint_id}/history
### Purpose
Retrieve complaint-scoped audit timeline (user actions + workflow transitions).

### Request
- Path parameter: complaint_id
- Optional query: from_date, to_date, action_type

### Response
```json
{
  "complaint_id": "d2f3e9d2-79ef-4e08-8fa9-7f9b9e45f0a1",
  "history": [
    {
      "event_time": "2026-08-02T10:11:00Z",
      "actor": "intake.user01",
      "action_type": "created",
      "entity_type": "complaints"
    },
    {
      "event_time": "2026-08-02T10:18:00Z",
      "actor": "system.ai",
      "action_type": "extracted",
      "entity_type": "ai_logs"
    }
  ]
}
```

### Validation
- complaint_id required and valid.
- query filters checked against supported values.

### Error Codes
- 404 complaint not found.
- 422 invalid filter values.
- 401/403 auth failures.

### Authentication
- Bearer token required.
- Allowed roles: qa_investigator, qa_manager, compliance_reviewer.

---

## 14) GET /api/v1/history
### Purpose
Retrieve cross-complaint audit history for compliance and monitoring.

### Request
- Query parameters:
  - actor
  - action_type
  - entity_type
  - from_date
  - to_date
  - page
  - page_size

### Response
```json
{
  "items": [
    {
      "event_time": "2026-08-02T10:24:00Z",
      "complaint_number": "CMP-2026-0018",
      "actor": "qa.investigator01",
      "action_type": "correction_applied",
      "entity_type": "complaints"
    }
  ],
  "page": 1,
  "page_size": 50,
  "total": 2082
}
```

### Validation
- page bounds and filter enums enforced.
- date range must be valid and logical.

### Error Codes
- 422 invalid query filter.
- 401/403 auth failures.

### Authentication
- Bearer token required.
- Allowed roles: qa_manager, compliance_reviewer.

---

## 15) GET /api/v1/complaints/{complaint_id}/attachments
### Purpose
List all attachment metadata for a complaint.

### Request
- Path parameter: complaint_id

### Response
```json
{
  "complaint_id": "d2f3e9d2-79ef-4e08-8fa9-7f9b9e45f0a1",
  "attachments": [
    {
      "attachment_id": "13b06914-e520-4e82-8d5e-1f28aeb3f5ff",
      "file_name": "complaint_2026_07_22.pdf",
      "file_mime_type": "application/pdf",
      "attachment_status": "processed",
      "uploaded_at": "2026-08-02T10:12:14Z"
    }
  ]
}
```

### Validation
- complaint_id format and existence checks.

### Error Codes
- 404 complaint not found.
- 422 invalid complaint_id format.
- 401/403 auth failures.

### Authentication
- Bearer token required.
- Allowed roles: intake_specialist, qa_investigator, qa_manager, compliance_reviewer.

---

## 16) GET /api/v1/complaints/{complaint_id}/ai-logs
### Purpose
Retrieve AI execution logs for complaint traceability.

### Request
- Path parameter: complaint_id
- Optional query: agent_name, status, from_date, to_date

### Response
```json
{
  "complaint_id": "d2f3e9d2-79ef-4e08-8fa9-7f9b9e45f0a1",
  "ai_logs": [
    {
      "ai_run_id": "AIRUN-331",
      "agent_name": "complaint_extraction_agent",
      "model_name": "gemma2-9b-it",
      "execution_status": "success",
      "started_at": "2026-08-02T10:16:12Z",
      "completed_at": "2026-08-02T10:16:16Z"
    }
  ]
}
```

### Validation
- complaint_id must exist.
- optional filters must match supported values.

### Error Codes
- 404 complaint not found.
- 422 invalid filter values.
- 401/403 auth failures.

### Authentication
- Bearer token required.
- Allowed roles: qa_investigator, qa_manager, compliance_reviewer.

---

## Workflow Mapping to Example Endpoints
| Example | Canonical Design Endpoint |
|---|---|
| POST /upload | POST /api/v1/complaints/{complaint_id}/upload |
| POST /extract | POST /api/v1/complaints/{complaint_id}/extract |
| POST /risk | POST /api/v1/complaints/{complaint_id}/risk |
| POST /summary | POST /api/v1/complaints/{complaint_id}/summary |
| POST /save | POST /api/v1/complaints/{complaint_id}/save |
| GET /complaints | GET /api/v1/complaints |
| GET /history | GET /api/v1/history |

## Endpoint Lifecycle Order
```mermaid
flowchart LR
  A[POST /complaints] --> B[POST /complaints/{id}/upload]
  B --> C[POST /complaints/{id}/extract]
  C --> D[POST /complaints/{id}/validate]
  D --> E[POST /complaints/{id}/risk]
  E --> F[POST /complaints/{id}/summary]
  F --> G[POST /complaints/{id}/duplicates]
  G --> H[POST /complaints/{id}/capa]
  H --> I[POST /complaints/{id}/corrections]
  I --> J[POST /complaints/{id}/save]
```

## Security Notes
- All endpoints require bearer authentication.
- Role checks are mandatory at endpoint level.
- Sensitive actions (corrections, risk override, save) must generate audit events.
- High-risk complaint save requires qa_manager authorization.