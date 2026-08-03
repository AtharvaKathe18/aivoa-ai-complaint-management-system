# Functional Requirements

## Functional Requirement List
| ID | Requirement |
|---|---|
| FR-01 | The system shall accept complaint text input. |
| FR-02 | The system shall accept complaint PDF upload. |
| FR-03 | The system shall extract structured complaint information using AI. |
| FR-04 | The system shall auto-fill the complaint form using extracted data. |
| FR-05 | The system shall allow conversational corrections to extracted complaint data. |
| FR-06 | The system shall perform AI Risk Assessment for the complaint. |
| FR-07 | The system shall generate a complaint summary. |
| FR-08 | The system shall recommend CAPA actions. |
| FR-09 | The system shall detect duplicate complaints. |
| FR-10 | The system shall save the complaint record into PostgreSQL. |

## Requirement Flow Mapping
| Workflow Step | Linked Requirements |
|---|---|
| Intake | FR-01, FR-02 |
| AI Structuring | FR-03, FR-04 |
| Human Adjustment | FR-05 |
| AI Decision Support | FR-06, FR-07, FR-08 |
| Similarity Check | FR-09 |
| Persistence | FR-10 |
