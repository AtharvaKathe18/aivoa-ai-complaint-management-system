# Risks, Assumptions, Dependencies

## Risk Register
| Risk ID | Risk Description | Impact | Likelihood | Mitigation |
|---|---|---|---|---|
| R-01 | AI extraction misses critical batch details from noisy PDFs | High | Medium | Add mandatory human validation and source snippet review |
| R-02 | Risk assessment explanations are too generic | Medium | Medium | Use stage-specific prompt constraints and reviewer feedback loop |
| R-03 | Duplicate detection yields false positives | Medium | Medium | Present confidence + evidence and require reviewer decision |
| R-04 | Scope creep into non-required integrations | Medium | Medium | Enforce strict in-scope boundaries from assignment document |
| R-05 | Incomplete audit metadata in final design | High | Low | Include explicit audit requirements in DB and API documents |

## Assumptions
| Assumption ID | Statement |
|---|---|
| A-01 | Complaint input is in English for assignment scope |
| A-02 | PDF content is text-extractable or OCR-ready before AI stage |
| A-03 | Human reviewer roles are available for final approval stages |
| A-04 | PostgreSQL is the single source of complaint truth |

## Dependencies
| Dependency ID | Dependency | Why It Matters |
|---|---|---|
| D-01 | Groq API access to gemma2-9b-it | Required for all AI generation tasks |
| D-02 | LangGraph workflow definition | Needed to orchestrate deterministic AI steps |
| D-03 | React + Redux UI readiness | Required for review, correction, and save flows |
| D-04 | FastAPI service contracts | Needed for frontend-backend integration |

## Monitoring Cadence
- Weekly risk review with updated status.
- Dependency verification at each milestone gate.
- Assumption validation during scenario walkthroughs.
