# AI Use Cases

## Use Case Matrix
| Use Case ID | Capability | Input | Output | Primary Reviewer |
|---|---|---|---|---|
| UC-AI-01 | Complaint extraction | Complaint text + PDF text | Structured complaint draft | Intake Specialist |
| UC-AI-02 | Conversational correction | User instruction in chat | Updated structured fields | QA Investigator |
| UC-AI-03 | Risk assessment | Finalized complaint draft | Risk label + rationale | QA Investigator |
| UC-AI-04 | Complaint summary | Verified complaint fields | Narrative summary | QA Manager |
| UC-AI-05 | CAPA recommendation | Complaint category + risk context | CAPA option list | QA Investigator |
| UC-AI-06 | Duplicate detection | New complaint vector/keywords | Similar complaint candidates | QA Investigator |

## End-to-End AI Graph
```mermaid
flowchart TD
  A[Input: Text or PDF] --> B[Normalize and Merge Input]
  B --> C[Extraction Node]
  C --> D[Field Validation Node]
  D --> E[Auto-Fill Complaint Draft]
  E --> F[Conversation Correction Node]
  F --> G[Risk Assessment Node]
  G --> H[Complaint Summary Node]
  H --> I[CAPA Recommendation Node]
  I --> J[Duplicate Detection Node]
  J --> K[Human Review Gate]
  K --> L[Persist to PostgreSQL]
```

## Use Case Details
### UC-AI-01 Complaint Extraction
- Target fields: product name, dosage form, batch/lot, complaint category, event description, occurrence date, reporter type.
- Input evidence priority: explicit field mentions in text, then contextual inference.
- Reviewer action: confirm or edit high-impact fields.

### UC-AI-02 Conversational Correction
- Example input: "Change lot number to AMX2405 and complaint category to packaging integrity."
- Expected behavior: update fields, record change reason, refresh dependent outputs.
- Updated outputs: summary, risk, and CAPA may be regenerated after corrections.

### UC-AI-03 Risk Assessment
- Output shape: risk level (Low/Medium/High), rationale, escalation recommendation.
- Typical triggers for High: contamination signals, patient harm indicators, sterility concerns.

### UC-AI-04 Complaint Summary
- Produces concise, QA-ready narrative with issue, impacted product/batch, and current status.
- Avoids unsupported claims; references only captured complaint information.

### UC-AI-05 CAPA Recommendation
- Suggests actions grouped by containment, investigation, and prevention.
- Example actions: hold affected batch, inspect packaging line, review storage conditions.

### UC-AI-06 Duplicate Detection
- Compares complaint against historical records by product, batch, issue pattern, and symptom keywords.
- Produces ranked candidate duplicates for reviewer decision.

## Realistic Example
| Input Snippet | AI Outcome |
|---|---|
| "Amoxicillin capsules from batch AMX2405 have sulfur smell and discoloration." | Extract category: product appearance; risk: high candidate; CAPA: hold batch and initiate root-cause check |
