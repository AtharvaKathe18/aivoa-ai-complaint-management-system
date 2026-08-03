# Domain Model and Entities

## Core Entities
| Entity | Purpose |
|---|---|
| complaints | Master complaint record with current approved values |
| complaint_sources | Raw inputs including text body and file metadata |
| complaint_ai_runs | One record per AI workflow execution |
| complaint_field_history | Field-level before/after corrections |
| complaint_risk_assessments | AI and final human risk decisions |
| complaint_capa_recommendations | Suggested and selected CAPA actions |
| complaint_duplicates | Similar complaint links and reviewer decision |
| audit_events | Cross-entity audit trail |

## Logical ER View
```mermaid
erDiagram
  complaints ||--o{ complaint_sources : has
  complaints ||--o{ complaint_ai_runs : processed_by
  complaints ||--o{ complaint_field_history : changed_by
  complaints ||--o{ complaint_risk_assessments : assessed_by
  complaints ||--o{ complaint_capa_recommendations : has
  complaints ||--o{ complaint_duplicates : matched_with
  complaints ||--o{ audit_events : generates
```

## Entity Details
### complaints
- Contains approved complaint data used by operations.
- Key fields: complaint_id, product_name, batch_lot, category, final_risk_level, status, created_at, updated_at.

### complaint_ai_runs
- Tracks each LangGraph execution context.
- Key fields: run_id, complaint_id, model_name, model_version, workflow_version, run_status, started_at, completed_at.

### complaint_field_history
- Stores delta for critical fields.
- Key fields: history_id, complaint_id, field_name, old_value, new_value, change_reason, changed_by, changed_at.

### complaint_duplicates
- Stores similarity references and reviewer decision.
- Key fields: complaint_id, matched_complaint_id, similarity_score, decision, reviewed_by.

## Example Record Narrative
Complaint CMP-2026-018 references batch AMX2405 discoloration. AI run R-331 extracts category "appearance/odor". Investigator corrects reporter type and confirms risk High. Duplicate check links CMP-2026-004 with score 0.88 and marks it "related trend".

## Design Decisions
1. Separate AI run data from final complaint table to preserve historical reproducibility.
2. Keep field history as append-only for compliance-friendly auditing.
3. Store duplicate results as explicit relations, not transient UI output.
