# Model and Prompt Strategy

## Selected Model
| Item | Value | Decision Reason |
|---|---|---|
| Provider | Groq API | Low-latency inference for workflow steps |
| Model | gemma2-9b-it | Strong instruction-following for structured extraction and summaries |
| Orchestrator | LangGraph | Deterministic multi-node pipeline and state transitions |

## Prompting Strategy by Stage
| Stage | Prompt Intent | Output Expectation |
|---|---|---|
| Extraction | Convert narrative into fixed schema | Structured field/value map |
| Correction | Apply user correction safely | Delta update + confirmation text |
| Risk Assessment | Evaluate complaint severity context | Risk class + rationale |
| Summary | Produce concise QA summary | Paragraph with key facts |
| CAPA | Recommend practical quality actions | Categorized CAPA options |
| Duplicate | Compare against candidate complaints | Ranked similarity list |

## Structured Extraction Schema
| Field | Description | Example |
|---|---|---|
| complaint_id_draft | Temporary identifier | CMP-DRAFT-2026-001 |
| product_name | Reported product | Amoxicillin 500 mg Capsule |
| batch_lot | Batch or lot number | AMX2405 |
| issue_category | Complaint category | Product appearance/odor |
| issue_description | Normalized issue text | Capsules with sulfur-like odor and discoloration |
| reporter_type | Source type | Hospital pharmacist |
| event_date | Date of occurrence if known | 2026-07-22 |

## Prompt Governance Decisions
1. Prompts are versioned and linked to workflow version.
2. Critical fields cannot be finalized without human review.
3. Prompt updates require regression testing on demo complaint set.

## Quality Evaluation Metrics
| Metric | Definition | Target for Assignment |
|---|---|---|
| Field completeness | Required fields populated after extraction | Greater than or equal to 90 percent before human edits |
| Correction success | User correction applied accurately | Greater than or equal to 95 percent |
| Duplicate usefulness | Reviewer agreement on surfaced duplicates | Greater than or equal to 80 percent |
| Risk rationale quality | Reviewer rating of explanation clarity | Majority rated clear |

## Example Prompt Decision
When extracting batch/lot numbers, prioritize exact uppercase alphanumeric patterns near keywords such as "Batch", "Lot", or "Mfg" to reduce false capture from unrelated IDs.
