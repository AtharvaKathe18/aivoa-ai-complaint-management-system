# Retention and Audit Requirements

## Retention Categories
| Data Category | Minimum Retention Intent | Reason |
|---|---|---|
| Complaint master records | Long-term quality record retention | Trend and compliance support |
| AI workflow artifacts | Retained with complaint record context | Explainability and reproducibility |
| Field change history | Retained as audit evidence | Accountability |
| Access and action logs | Retained for monitoring and review | Security and compliance |

## Audit Event Model
| Event Type | Captured Data |
|---|---|
| Complaint created | actor, timestamp, source type |
| AI extraction completed | model, workflow version, key outputs |
| Field corrected | field name, old/new value, reason, actor |
| Risk approved | ai risk, final risk, approver |
| Final save | complaint status transition, actor |

## ALCOA+ Alignment Notes
| Principle | Implementation Intent |
|---|---|
| Attributable | Every update linked to user identity |
| Legible | Structured records and readable rationale |
| Contemporaneous | Event timestamps captured at action time |
| Original | Preserve raw input and first AI extraction snapshot |
| Accurate | Human verification required before finalization |

## Example Audit Trail
1. 2026-07-22 10:17: Complaint created from PDF upload.
2. 2026-07-22 10:18: AI extraction completed using gemma2-9b-it.
3. 2026-07-22 10:22: Batch corrected from AMX2450 to AMX2405 by investigator.
4. 2026-07-22 10:24: Risk updated from Medium to High with rationale.
5. 2026-07-22 10:29: Complaint saved as Under Investigation.

## Design Decisions
- Keep immutable append-only audit records.
- Store workflow and prompt versions with AI events.
- Block destructive overwrite of previous AI outputs.
