# Data Dictionary

## complaints
| Field | Type | Required | Description | Example |
|---|---|---|---|---|
| complaint_id | text | Yes | Unique complaint identifier | CMP-2026-018 |
| received_at | timestamp | Yes | Complaint intake timestamp | 2026-07-22 10:15:00 |
| reporter_type | text | Yes | Source profile | Hospital pharmacist |
| product_name | text | Yes | Product under complaint | Amoxicillin 500 mg Capsule |
| batch_lot | text | Yes | Batch or lot reference | AMX2405 |
| issue_category | text | Yes | Normalized complaint category | Product appearance/odor |
| issue_description | text | Yes | Final reviewed issue details | Sulfur-like odor and discoloration |
| final_risk_level | text | Yes | Approved risk class | High |
| status | text | Yes | Workflow state | Under Investigation |

## complaint_sources
| Field | Type | Required | Description | Example |
|---|---|---|---|---|
| source_id | text | Yes | Source entry ID | SRC-2026-018-1 |
| complaint_id | text | Yes | Parent complaint link | CMP-2026-018 |
| source_type | text | Yes | Input type | PDF |
| source_filename | text | No | Uploaded file name | complaint_hospital_0722.pdf |
| source_text_excerpt | text | Yes | Parsed or entered text | "Capsules smell unusual..." |

## complaint_ai_runs
| Field | Type | Required | Description | Example |
|---|---|---|---|---|
| run_id | text | Yes | AI execution ID | AIRUN-331 |
| complaint_id | text | Yes | Parent complaint | CMP-2026-018 |
| model_name | text | Yes | LLM identifier | gemma2-9b-it |
| provider | text | Yes | Model provider | Groq |
| workflow_version | text | Yes | LangGraph flow version | wf-v1.2 |
| run_status | text | Yes | Completion state | completed |

## complaint_risk_assessments
| Field | Type | Required | Description | Example |
|---|---|---|---|---|
| assessment_id | text | Yes | Risk entry ID | RISK-908 |
| complaint_id | text | Yes | Parent complaint | CMP-2026-018 |
| ai_risk_level | text | Yes | AI-proposed risk | Medium |
| final_risk_level | text | Yes | Human-approved risk | High |
| rationale | text | Yes | Risk explanation | Potential contamination indicator |
| approved_by | text | Yes | Reviewer identity | qa.investigator01 |

## complaint_capa_recommendations
| Field | Type | Required | Description | Example |
|---|---|---|---|---|
| recommendation_id | text | Yes | CAPA entry ID | CAPA-554 |
| complaint_id | text | Yes | Parent complaint | CMP-2026-018 |
| capa_type | text | Yes | Action class | Containment |
| recommendation_text | text | Yes | Suggested action | Hold batch AMX2405 pending inspection |
| selected | boolean | Yes | Chosen by reviewer | true |

## Naming and Integrity Rules
1. IDs use deterministic prefixes by entity.
2. Critical text fields are non-null after final save.
3. Field history is required for product_name, batch_lot, issue_category, and final_risk_level changes.
