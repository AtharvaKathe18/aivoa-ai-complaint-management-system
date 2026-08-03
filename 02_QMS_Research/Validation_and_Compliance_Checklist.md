# Validation and Compliance Checklist

## Validation Strategy
Validation follows a risk-based approach for an AI-assisted quality workflow system. The goal is to show that intended use is met consistently and that review controls mitigate AI uncertainty.

## Lifecycle Checklist
| Area | Requirement | Evidence Artifact | Status |
|---|---|---|---|
| Intended Use | Clear statement of complaint workflow scope | Approved assignment scope document | Planned |
| Requirements Traceability | Functional and non-functional IDs mapped to design | Requirement matrix | Planned |
| AI Workflow Validation | Extraction, risk, summary, CAPA, duplicate stages tested | Test protocol and results | Planned |
| Data Integrity | Audit fields recorded for each save/update | Data model review + API tests | Planned |
| Access Control | Role permissions defined and verified | Role matrix + auth tests | Planned |
| Change Control | Prompt and workflow changes versioned | Change log and approval notes | Planned |

## Role-Based Approval Matrix
| Artifact | Author | Reviewer | Approver |
|---|---|---|---|
| AI prompt strategy | AI Engineer | QA Investigator | QA Manager |
| API contract | Backend Engineer | Product Engineer | Technical Lead |
| Risk classification policy | QA Investigator | Compliance Reviewer | QA Manager |

## Example Test Scenarios
| Scenario ID | Test Description | Expected Result |
|---|---|---|
| VAL-EX-01 | Upload PDF with batch number in body text | Batch field extracted and editable |
| VAL-RISK-02 | Complaint mentions odor + patient discomfort | Risk flagged for escalation review |
| VAL-DUP-03 | Submit complaint similar to existing batch issue | Duplicate warning shown before save |

## Deviation Log Template
| Deviation ID | Observation | Impact | Corrective Action | Owner |
|---|---|---|---|---|
| DV-001 | Initial extraction missed lot AMX2405 in low-quality PDF footer text | Medium: risk triage delayed until manual correction | Add OCR quality gate and mandatory batch confirmation on extraction review screen | QA Investigator |
