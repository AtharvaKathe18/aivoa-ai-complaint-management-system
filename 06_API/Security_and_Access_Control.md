# Security and Access Control

## Access Model
| Role | Permissions |
|---|---|
| Intake Specialist | Create draft, run extraction, submit initial corrections |
| QA Investigator | Perform detailed corrections, run risk/summary/CAPA, review duplicates |
| QA Manager | Approve high-risk finalization and closure decisions |
| Compliance Reviewer | View audit logs and records for inspection |

## API Security Controls
| Control | Design Decision |
|---|---|
| Authentication | Token-based session to identify acting user |
| Authorization | Role checks per endpoint and action |
| Input validation | Strict request schema validation in FastAPI |
| Audit logging | All sensitive actions written to audit events |
| File handling | Restrict upload types to approved complaint document formats |

## Data Protection Controls
- Limit exposure of raw complaint text to authorized roles.
- Mask sensitive reporter identifiers in non-essential views.
- Retain only required complaint source artifacts per policy.

## Security Event Examples
| Event | Required Logging |
|---|---|
| Unauthorized finalize attempt | user, endpoint, timestamp, denied reason |
| Repeated invalid correction requests | user, payload summary, validation errors |
| Access to high-risk complaint details | user, complaint_id, access timestamp |

## Design Decisions
1. Risk-level override actions require stronger role checks.
2. Audit endpoints are read-only for compliance roles.
3. Finalization endpoint enforces completion of required review stages.
