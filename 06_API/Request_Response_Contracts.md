# Request and Response Contracts

## 1) Create Complaint Draft
### Request
| Field | Type | Required | Example |
|---|---|---|---|
| source_type | string | Yes | text or pdf |
| complaint_text | string | Conditional | "Capsules smelled unusual..." |
| source_filename | string | Conditional | complaint_0722.pdf |
| reported_by | string | Yes | hospital_pharmacist |

### Response
| Field | Type | Example |
|---|---|---|
| complaint_id | string | CMP-DRAFT-2026-018 |
| status | string | draft_created |
| created_at | datetime | 2026-07-22T10:17:00Z |

## 2) Run Extraction
### Response Fields
| Field | Description | Example |
|---|---|---|
| run_id | AI execution reference | AIRUN-331 |
| extracted_fields | Structured data map | product_name, batch_lot, category |
| confidence_notes | Human review hints | batch_lot low confidence |

## 3) Apply Conversational Correction
### Request
| Field | Type | Example |
|---|---|---|
| instruction | string | Change batch lot to AMX2405 |
| changed_by | string | qa.investigator01 |
| reason | string | Corrected from source PDF line 3 |

### Response
| Field | Type | Example |
|---|---|---|
| updated_fields | object | batch_lot updated |
| dependent_refresh | list | summary, risk |
| status | string | correction_applied |

## 4) Risk Assessment
### Response
| Field | Description | Example |
|---|---|---|
| ai_risk_level | AI risk label | Medium |
| rationale | AI explanation | Potential packaging integrity issue |
| escalation_flag | Human review indicator | true |

## 5) CAPA Recommendation
### Response
| Field | Description | Example |
|---|---|---|
| recommendations | CAPA list | containment/investigation/prevention actions |
| generated_from | Evidence context | issue_category + risk + complaint text |

## 6) Duplicate Detection
### Response
| Field | Description | Example |
|---|---|---|
| matches | Candidate list | complaint IDs with score |
| top_match_score | Highest similarity score | 0.88 |
| reviewer_action_required | Whether decision is needed | true |

## 7) Finalize Complaint
### Request
| Field | Type | Required |
|---|---|---|
| final_risk_level | string | Yes |
| selected_capa_ids | list | Yes |
| approver_id | string | Yes |

### Response
| Field | Example |
|---|---|
| status | finalized |
| complaint_id | CMP-2026-018 |
| saved_at | 2026-07-22T10:29:00Z |

## Realistic Contract Example
A complaint draft created from PDF is extracted with batch AMX2450. Reviewer correction endpoint updates to AMX2405 with reason. Risk endpoint re-runs and returns High due to odor + discoloration + hospital source context.
