# Persona and User Journeys

## Primary Personas
| Persona | Responsibilities | Frustrations Today | System Value |
|---|---|---|---|
| Complaint Intake Specialist | Enter complaint details and attach evidence | Manual retyping from emails/PDFs | AI extraction reduces data entry effort |
| QA Investigator | Validate facts, classify risk, initiate CAPA | Incomplete and inconsistent intake quality | Structured complaint draft with correction workflow |
| QA Manager | Approve critical decisions and closure | Limited visibility into decision history | Audit-ready timeline of AI and human actions |

## Journey 1: New Complaint Intake
```mermaid
sequenceDiagram
  participant U as Intake Specialist
  participant UI as React UI
  participant API as FastAPI
  participant WF as LangGraph
  participant LLM as Groq gemma2-9b-it

  U->>UI: Submit text/PDF complaint
  UI->>API: Create complaint draft request
  API->>WF: Start extraction workflow
  WF->>LLM: Extract structured fields
  LLM-->>WF: Field candidates + confidence
  WF-->>API: Draft extraction payload
  API-->>UI: Auto-filled complaint form
  U->>UI: Review and correct
```

## Journey 2: Conversational Correction
| Step | User Action | System Response |
|---|---|---|
| 1 | User types: "Batch is AMX2405, not AMX2450" | Redux updates correction intent |
| 2 | System revalidates dependent fields | Form field and summary update |
| 3 | User requests revised summary | New summary generated from updated state |

## Journey 3: Finalization and Save
1. Investigator confirms extracted fields.
2. Reviews AI risk and CAPA suggestions.
3. Checks duplicate complaint matches.
4. Selects final risk class and CAPA actions.
5. Saves complaint to PostgreSQL.

## Realistic Example Snapshot
| Field | Example Value |
|---|---|
| Product Name | Amoxicillin 500 mg Capsule |
| Batch/Lot | AMX2405 |
| Complaint Category | Product appearance/odor |
| Severity Hint | Potential patient safety concern |
| Suggested Risk | High (requires QA manager review) |
