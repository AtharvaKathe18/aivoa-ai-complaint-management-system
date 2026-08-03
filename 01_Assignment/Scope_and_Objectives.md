# Scope and Objectives

## Product Scope
The assignment covers end-to-end complaint intake and AI-assisted documentation support for pharmaceutical quality complaints.

## In Scope
| Area | Included Functionality |
|---|---|
| Input channels | Free-text complaint entry and PDF upload |
| AI extraction | Convert unstructured complaint to structured fields |
| Form support | Auto-fill fields and allow human corrections |
| Conversational editing | Chat-style corrections to update extracted data |
| AI quality support | Risk assessment, complaint summary, CAPA recommendations |
| Intelligence support | Duplicate complaint detection before final save |
| Data persistence | Save complaint, AI outputs, and review actions to PostgreSQL |

## Out of Scope
| Area | Excluded Functionality |
|---|---|
| ERP/LIMS integration | No direct integration in this assignment phase |
| Multi-language translation workflows | Not required for initial release |
| Automated regulatory submissions | No direct health authority reporting module |

## Objectives
1. Create a reliable AI-assisted intake process for pharma complaints.
2. Preserve human oversight for all complaint-critical decisions.
3. Provide traceable AI output artifacts for review.
4. Establish a reusable architecture based on React, Redux, FastAPI, LangGraph, Groq, and PostgreSQL.

## Functional Requirements
| ID | Requirement |
|---|---|
| FR-01 | User can submit complaint as text. |
| FR-02 | User can upload complaint PDF. |
| FR-03 | System extracts structured complaint attributes. |
| FR-04 | Extracted attributes auto-populate complaint form. |
| FR-05 | User can correct extraction via form edit and conversation. |
| FR-06 | System provides AI risk assessment with rationale. |
| FR-07 | System produces complaint summary draft. |
| FR-08 | System suggests CAPA options linked to issue type. |
| FR-09 | System detects similar prior complaints. |
| FR-10 | Final complaint and audit metadata are saved in database. |

## Non-Functional Requirements
| ID | Requirement |
|---|---|
| NFR-01 | All complaint actions are auditable. |
| NFR-02 | API responses use documented contract structure. |
| NFR-03 | UX remains readable for long complaint narratives using Inter font. |
| NFR-04 | AI workflow stages are deterministic and explainable. |

## Design Decisions
- LangGraph is used to represent explicit AI stages and review gates.
- Redux centralizes complaint draft state to avoid mismatch across form and chat correction flows.
- PostgreSQL stores both final fields and AI processing evidence for traceability.
