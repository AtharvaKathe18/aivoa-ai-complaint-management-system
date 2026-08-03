# Pharmaceutical Knowledge for Software Implementation

## Purpose
This document captures only the pharmaceutical domain knowledge needed to design and build the complaint management software.

## 1) QMS (Quality Management System)
### Software-Relevant Meaning
QMS is the controlled process framework that defines how complaint records are created, reviewed, approved, and retained.

### What the Software Must Support
| Area | Software Requirement |
|---|---|
| Traceability | Store who changed what, when, and why |
| Controlled workflow | Enforce stage transitions (intake, review, risk, CAPA, close) |
| Record integrity | Keep immutable audit history for key decisions |
| Review roles | Separate intake, investigation, and approval permissions |

## 2) Customer Complaint Module
### Software-Relevant Meaning
The complaint module is the central workflow that captures complaint evidence and transforms it into a reviewable quality record.

### Required Module Capabilities
| Capability | Why It Is Required |
|---|---|
| Text/PDF intake | Complaints arrive in unstructured formats |
| AI field extraction | Convert narrative to structured fields |
| Editable auto-fill | Human validation before finalization |
| Risk + CAPA support | Standardized investigation and response support |
| Duplicate detection | Detect repeat issues and trend signals |
| Final persistence | Complaint becomes a formal record in PostgreSQL |

## 3) Complaint Lifecycle
### Lifecycle Model for This System
| Stage | System Action | Required Output |
|---|---|---|
| Intake | Accept complaint text or PDF | Raw complaint source record |
| Structuring | Run AI extraction and auto-fill form | Draft structured complaint |
| Review | Apply form edits and conversational corrections | Reviewed draft fields |
| Assessment | Generate risk, summary, and CAPA options | Decision-support artifacts |
| Similarity check | Detect potential duplicates | Duplicate match list |
| Finalization | Save approved complaint | Final record + audit events |

### Lifecycle Control Rules
1. Final save is blocked until mandatory fields are reviewed.
2. Critical edits require reason capture.
3. High-risk outcomes require appropriate reviewer approval.

## 4) CAPA (Corrective and Preventive Action)
### Software-Relevant Meaning
CAPA is the action plan output linked to complaint findings.

### CAPA Data the System Should Store
| Data Element | Example |
|---|---|
| CAPA category | Containment, Corrective, Preventive |
| Recommendation text | Hold affected batch pending inspection |
| Selection status | Selected or not selected by reviewer |
| Linked complaint ID | CMP-2026-018 |
| Reviewer | qa.investigator01 |

### Implementation Guidance
- Generate CAPA options from complaint category and risk context.
- Keep CAPA recommendations editable before finalization.
- Persist selected CAPA with complaint record for downstream action tracking.

## 5) Root Cause Analysis
### Software-Relevant Meaning
Root Cause Analysis is the investigation hypothesis process after complaint intake.

### Scope for This Assignment
This system does not automate full RCA. It supports RCA readiness by preserving structured evidence and investigation context.

### RCA-Ready Data Requirements
| Requirement | Purpose |
|---|---|
| Consistent issue categorization | Compare similar incidents |
| Batch and product traceability | Link complaint to manufacturing scope |
| Change history | Understand evolution of interpretation |
| Summary + rationale | Provide investigation starting context |

## 6) API vs FDF
### Definitions Needed for Data Modeling
| Term | Meaning | Software Use |
|---|---|---|
| API | Active Pharmaceutical Ingredient | Product composition context for complaint records |
| FDF | Finished Dosage Form | Final product form sold/distributed (tablet, capsule, syrup) |

### Why This Matters in the App
- Complaint forms should distinguish ingredient context from finished product presentation.
- Duplicate detection can improve when both API context and FDF context are available.
- Risk and CAPA recommendations may differ by FDF type.

### Suggested Data Fields
| Field | Example |
|---|---|
| product_name | Amoxicillin 500 mg Capsule |
| fdf_type | Capsule |
| api_name | Amoxicillin |
| strength | 500 mg |

## 7) Risk Classification
### Software-Relevant Meaning
Risk classification is the severity decision stage used to prioritize response and escalation.

### Risk Output Shape
| Field | Description |
|---|---|
| ai_risk_level | AI-proposed class (Low, Medium, High) |
| final_risk_level | Human-approved class |
| rationale | Why this level was assigned |
| escalation_flag | Whether extra review is required |

### System Rules
1. AI risk is advisory, not final.
2. Final risk requires human approval.
3. Risk changes must be auditable.

## 8) Batch Numbers
### Software-Relevant Meaning
Batch number is a primary traceability key for identifying manufacturing scope and repeated defects.

### Batch Handling Requirements
| Requirement | Reason |
|---|---|
| Extract batch from text/PDF | Core investigation field |
| Allow correction of extracted value | OCR and text ambiguity are common |
| Validate format consistency | Reduce false matches |
| Use batch in duplicate detection | Detect repeat batch issues |

### Example
Complaint text says batch AMX2405, PDF footer says AMX2450. Reviewer confirms AMX2405 and logs correction reason. Both values are retained in history.

## 9) Complaint Severity
### Software-Relevant Meaning
Complaint severity is the impact characterization used during triage and risk review.

### Severity Factors to Capture
| Factor | Example Signal |
|---|---|
| Potential patient impact | "Patient refused second dose due to odor" |
| Product defect type | Contamination sign, leakage, mislabeling |
| Scope | Single unit or multiple units |
| Recurrence | Similar complaints already recorded |

### Severity Handling in Software
- Severity indicators should be extracted into structured fields.
- Severity context should feed risk assessment and CAPA generation.
- Reviewer must be able to override AI interpretation with a reason.

## Minimum Data Model Checklist from This Knowledge
| Area | Must-Have Fields |
|---|---|
| Complaint identity | complaint_id, source_type, received_at |
| Product traceability | product_name, batch_number, fdf_type, api_name |
| Issue description | issue_category, issue_description, severity_indicators |
| Decision support | ai_risk_level, final_risk_level, rationale, summary |
| Corrective planning | capa_recommendations, selected_capa |
| Similarity | duplicate_matches, similarity_score, reviewer_decision |
| Audit | changed_by, changed_at, change_reason |
