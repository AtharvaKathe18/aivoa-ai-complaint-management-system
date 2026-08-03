# Information Architecture

## Navigation Model
```mermaid
flowchart TD
  A[Dashboard] --> B[New Complaint]
  A --> C[Complaint Queue]
  A --> D[Analytics]
  B --> B1[Input Text or Upload PDF]
  B --> B2[AI Extraction Review]
  B --> B3[Risk and CAPA]
  B --> B4[Duplicate Check]
  B --> B5[Finalize and Save]
  C --> C1[Complaint Detail]
  C1 --> C2[Audit Timeline]
```

## Screen Inventory
| Screen | Goal | Primary User | Key UI Components |
|---|---|---|---|
| Dashboard | Monitor complaint workload | QA Manager | Status cards, queue summary, risk distribution |
| New Complaint | Capture and process new complaint | Intake Specialist | Input panel, upload widget, extraction result form |
| AI Review Panel | Validate AI outputs | QA Investigator | Field confidence, source text references, correction actions |
| Risk and CAPA | Evaluate severity and action | QA Investigator | Risk rationale view, CAPA recommendation table |
| Duplicate Matches | Prevent duplicate investigations | QA Investigator | Similar complaint list with match score |
| Complaint Detail | Review full record | QA Manager/Compliance | Structured fields, summaries, decision timeline |

## State Partitioning (Redux)
| Slice | Purpose |
|---|---|
| complaintDraft | Current editable complaint fields |
| aiArtifacts | Extraction, summary, risk, CAPA results |
| conversation | Correction dialog messages and intents |
| duplicateMatches | Similar complaint candidates |
| workflowStatus | Stage progress and error states |

## IA Design Decisions
1. Workflow-first layout reduces user confusion in regulated processes.
2. AI details are visible but secondary to validated business fields.
3. Audit timeline appears in detail view to support review tasks.
