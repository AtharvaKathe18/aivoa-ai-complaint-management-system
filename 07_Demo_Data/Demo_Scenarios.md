# Demo Scenarios

## Scenario Execution Flow
```mermaid
flowchart LR
  A[Load Scenario Input] --> B[Run Extraction]
  B --> C[Review Auto-Fill]
  C --> D[Apply Conversational Correction]
  D --> E[Run Risk + CAPA]
  E --> F[Run Duplicate Detection]
  F --> G[Finalize and Save]
```

## Scenario Catalog
| Scenario ID | Complaint Theme | Input Type | Expected Risk Tendency | Duplicate Expectation |
|---|---|---|---|---|
| SCN-001 | Odor and discoloration in capsules | Text + PDF | High candidate | Likely duplicate with SCN-004 |
| SCN-002 | Bottle cap leakage | PDF | Medium candidate | Unique |
| SCN-003 | Label strength mismatch | Text | High candidate | Possible related complaint |
| SCN-004 | Similar odor issue on same batch family | Text | High candidate | Should match SCN-001 |

## Detailed Scenario Example: SCN-001
| Field | Value |
|---|---|
| Product | Amoxicillin 500 mg Capsule |
| Batch | AMX2405 |
| Source | Hospital pharmacy complaint PDF |
| Narrative | "Capsules have sulfur-like odor and dark specks; patient refused second dose." |
| Expected AI Extraction | product, batch, issue category, severity clues |
| Expected Human Correction | Confirm occurrence date from PDF footer |
| Expected CAPA Suggestions | Hold batch, inspect packaging and storage, initiate root-cause analysis |

## Duplicate Detection Validation Notes
- SCN-001 and SCN-004 share issue pattern and overlapping batch family; system should surface each as candidate duplicates.
- Reviewer decision should support both "duplicate" and "related trend" outcomes.

## Scenario Completion Checklist
| Checkpoint | Pass Criteria |
|---|---|
| Extraction quality | Required fields populated for review |
| Correction usability | User can update at least one critical field via conversation |
| Risk relevance | Risk rationale references complaint evidence |
| CAPA usefulness | Recommendations are specific and actionable |
| Save integrity | Complaint and audit artifacts persist successfully |
