# Complete AI Workflow Design (LangGraph Agent Blueprint)

## Purpose
This document defines the full complaint workflow as independent agents in the exact required sequence:

User Input
↓
PDF Processing
↓
Complaint Extraction
↓
Validation
↓
Risk Classification
↓
Summary Generation
↓
Duplicate Detection
↓
CAPA Recommendation
↓
User Corrections
↓
Database Save

This is a design-only specification. No LangGraph implementation is included.

## Workflow Sequence
```mermaid
flowchart TD
  A1[Agent 1: User Input Agent]
  A2[Agent 2: PDF Processing Agent]
  A3[Agent 3: Complaint Extraction Agent]
  A4[Agent 4: Validation Agent]
  A5[Agent 5: Risk Classification Agent]
  A6[Agent 6: Summary Generation Agent]
  A7[Agent 7: Duplicate Detection Agent]
  A8[Agent 8: CAPA Recommendation Agent]
  A9[Agent 9: User Corrections Agent]
  A10[Agent 10: Database Save Agent]

  A1 --> A2 --> A3 --> A4 --> A5 --> A6 --> A7 --> A8 --> A9 --> A10
```

## Shared Design Rules (All Agents)
| Rule | Description |
|---|---|
| R-01 | Every agent returns structured JSON only. |
| R-02 | Every agent includes status, confidence, and errors arrays. |
| R-03 | No agent finalizes complaint decisions without human-confirmable outputs. |
| R-04 | Every agent includes trace metadata: complaint_id, agent_name, timestamp_utc, model_name. |
| R-05 | If an upstream critical field is missing, downstream agents return blocked status with reason. |

## Shared Envelope (Expected in Each Agent Output)
```json
{
  "complaint_id": "CMP-DRAFT-2026-001",
  "agent_name": "<agent_name>",
  "status": "success",
  "confidence": 0.0,
  "errors": [],
  "warnings": [],
  "timestamp_utc": "2026-08-02T10:00:00Z",
  "model_name": "gemma2-9b-it"
}
```

---

## Agent 1: User Input Agent

### Purpose
Accept user complaint input in supported channels and normalize intake payload before AI processing.

### Input
- complaint_text (optional)
- file_reference (optional: PDF metadata)
- reporter context (source type, customer name if available)

### Output
- normalized intake package with source type and raw content pointers
- intake completeness indicators

### Prompt
"You are the User Input Agent for a pharmaceutical complaint workflow. Normalize incoming complaint text and/or file references into a standardized intake object. Do not infer missing complaint facts. Mark missing required intake elements explicitly."

### Expected JSON
```json
{
  "complaint_id": "CMP-DRAFT-2026-001",
  "agent_name": "user_input_agent",
  "status": "success",
  "confidence": 0.98,
  "intake": {
    "source_type": "text_or_pdf",
    "complaint_text": "Apollo Pharmacy reported discolored capsules...",
    "file_reference": {
      "file_name": "complaint_2026_07_22.pdf",
      "file_type": "application/pdf"
    },
    "reporter": {
      "complaint_source": "Pharmacy",
      "customer_name": "Apollo Pharmacy"
    },
    "required_input_missing": []
  },
  "errors": [],
  "warnings": []
}
```

### Failure Cases
- Neither text nor PDF provided.
- Unsupported file type.
- File metadata exists but file content is inaccessible.
- Intake payload exceeds allowed size.

---

## Agent 2: PDF Processing Agent

### Purpose
Extract machine-readable text and basic structure from complaint PDF content.

### Input
- complaint_id
- file_reference from User Input Agent

### Output
- extracted_text
- page-level extraction quality indicators
- processing warnings for low-confidence OCR zones

### Prompt
"You are the PDF Processing Agent. Convert the complaint PDF into clean text for downstream complaint extraction. Preserve original meaning, line order, and key identifiers such as product names, lot/batch numbers, dates, and quantities. Return extraction-quality warnings where text is uncertain."

### Expected JSON
```json
{
  "complaint_id": "CMP-DRAFT-2026-001",
  "agent_name": "pdf_processing_agent",
  "status": "success",
  "confidence": 0.91,
  "pdf_processing": {
    "pages_processed": 2,
    "extracted_text": "Apollo Pharmacy reported discolored capsules in Amoxicillin Capsules 500 mg...",
    "quality_flags": [
      {
        "page": 2,
        "issue": "low_ocr_confidence_footer"
      }
    ]
  },
  "errors": [],
  "warnings": ["Possible OCR ambiguity near lot number"]
}
```

### Failure Cases
- Corrupted or encrypted PDF.
- OCR fails on scanned pages.
- No usable text extracted.
- Extracted text language/encoding unreadable.

---

## Agent 3: Complaint Extraction Agent

### Purpose
Transform complaint text (direct text + processed PDF text) into structured complaint fields.

### Input
- normalized intake from Agent 1
- pdf_processing output from Agent 2

### Output
- structured complaint draft fields
- field-level confidence and evidence snippets

### Prompt
"You are the Complaint Extraction Agent. Extract structured complaint fields for pharmaceutical quality complaints. Use only evidence from provided text. Do not invent unknown values. Return null when not found and include field-level evidence snippets."

### Expected JSON
```json
{
  "complaint_id": "CMP-DRAFT-2026-001",
  "agent_name": "complaint_extraction_agent",
  "status": "success",
  "confidence": 0.88,
  "extracted_fields": {
    "product_name": "Amoxicillin Capsules",
    "product_strength_grade": "500 mg",
    "batch_lot_number": "AMX240602",
    "manufacturing_date": "2026-03",
    "expiry_date": "2028-02",
    "affected_quantity": "48 capsules",
    "complaint_source": "Pharmacy",
    "customer_name": "Apollo Pharmacy",
    "defect_summary": "Discolored capsules reported",
    "issue_category": "Product appearance"
  },
  "field_confidence": {
    "batch_lot_number": 0.72,
    "affected_quantity": 0.66
  },
  "field_evidence": {
    "batch_lot_number": "Batch number AMX240602",
    "defect_summary": "reported discolored capsules"
  },
  "errors": [],
  "warnings": ["Low confidence on affected quantity"]
}
```

### Failure Cases
- Conflicting values for same field across sources.
- Critical fields absent (product or batch).
- Non-standard complaint language causes ambiguous mapping.
- Extraction confidence below review threshold.

---

## Agent 4: Validation Agent

### Purpose
Validate extracted fields for completeness, format consistency, and logical coherence.

### Input
- extracted_fields + confidence from Agent 3

### Output
- validation report
- corrected normalization suggestions (non-destructive)
- block/pass decision for next stage

### Prompt
"You are the Validation Agent. Validate extracted complaint fields for required presence, format, and internal consistency. Do not overwrite source values; propose normalized suggestions separately. Flag blocking and non-blocking issues."

### Expected JSON
```json
{
  "complaint_id": "CMP-DRAFT-2026-001",
  "agent_name": "validation_agent",
  "status": "success",
  "confidence": 0.94,
  "validation": {
    "required_fields_present": true,
    "blocking_issues": [],
    "non_blocking_issues": [
      "manufacturing_date has month-year format; full date unavailable"
    ],
    "normalization_suggestions": {
      "affected_quantity": "48 capsules"
    },
    "pass_to_next_stage": true
  },
  "errors": [],
  "warnings": []
}
```

### Failure Cases
- Required fields missing (product_name, batch_lot_number, defect_summary).
- Invalid date format not parseable.
- Quantity format inconsistent.
- Multiple conflicting batch numbers with no clear primary.

---

## Agent 5: Risk Classification Agent

### Purpose
Classify complaint risk level and provide rationale for review.

### Input
- validated complaint fields from Agent 4

### Output
- ai risk class (Low/Medium/High)
- rationale and escalation recommendation

### Prompt
"You are the Risk Classification Agent for pharmaceutical complaints. Classify risk as Low, Medium, or High using only validated complaint evidence. Provide concise rationale and indicate if escalation is required."

### Expected JSON
```json
{
  "complaint_id": "CMP-DRAFT-2026-001",
  "agent_name": "risk_classification_agent",
  "status": "success",
  "confidence": 0.86,
  "risk_assessment": {
    "ai_risk_level": "High",
    "rationale": "Product appearance defect with potential patient impact and batch-specific traceability.",
    "escalation_required": true,
    "risk_factors": [
      "discoloration",
      "pharmacy-reported product quality concern"
    ]
  },
  "errors": [],
  "warnings": []
}
```

### Failure Cases
- Validation did not pass.
- Evidence too sparse for confident classification.
- Contradictory defect signals produce unstable risk output.

---

## Agent 6: Summary Generation Agent

### Purpose
Generate structured complaint summary for reviewer consumption.

### Input
- validated fields from Agent 4
- risk assessment from Agent 5

### Output
- concise, neutral complaint summary
- key facts section for audit readability

### Prompt
"You are the Summary Generation Agent. Generate a concise pharmaceutical complaint summary using validated fields and AI risk classification. Use factual language only. Do not introduce assumptions."

### Expected JSON
```json
{
  "complaint_id": "CMP-DRAFT-2026-001",
  "agent_name": "summary_generation_agent",
  "status": "success",
  "confidence": 0.9,
  "summary": {
    "narrative": "Apollo Pharmacy reported discolored Amoxicillin Capsules 500 mg associated with batch AMX240602. The complaint indicates a product appearance issue. AI risk classification is High and escalation is recommended.",
    "key_facts": {
      "product": "Amoxicillin Capsules 500 mg",
      "batch": "AMX240602",
      "issue": "Discoloration",
      "risk": "High"
    }
  },
  "errors": [],
  "warnings": []
}
```

### Failure Cases
- Missing critical fields from validation stage.
- Summary contains unsupported claims.
- Overly verbose output violating summary style constraints.

---

## Agent 7: Duplicate Detection Agent

### Purpose
Detect likely duplicate or related complaints from historical complaint records.

### Input
- validated fields from Agent 4
- existing complaint index/search results from data layer

### Output
- ranked duplicate candidates
- match reasoning and threshold decision

### Prompt
"You are the Duplicate Detection Agent. Compare the current complaint to existing complaints using product, batch, issue category, and defect text similarity. Return ranked candidates with scores and short reasons."

### Expected JSON
```json
{
  "complaint_id": "CMP-DRAFT-2026-001",
  "agent_name": "duplicate_detection_agent",
  "status": "success",
  "confidence": 0.84,
  "duplicate_detection": {
    "has_likely_duplicate": true,
    "top_candidates": [
      {
        "matched_complaint_id": "CMP-2026-004",
        "similarity_score": 0.88,
        "reason": "Same product family, overlapping batch pattern, similar discoloration description"
      }
    ],
    "review_required": true
  },
  "errors": [],
  "warnings": []
}
```

### Failure Cases
- Historical complaint corpus unavailable.
- Similarity scores unstable due to sparse text.
- Excessive false positives for common complaint language.

---

## Agent 8: CAPA Recommendation Agent

### Purpose
Recommend CAPA actions based on validated complaint details, risk, and duplicate context.

### Input
- validated fields from Agent 4
- risk assessment from Agent 5
- duplicate detection from Agent 7

### Output
- categorized CAPA recommendation list
- justification for each recommended action

### Prompt
"You are the CAPA Recommendation Agent. Recommend practical CAPA actions for this complaint. Group actions under containment, corrective, and preventive categories. Base recommendations only on complaint evidence, risk level, and duplicate context."

### Expected JSON
```json
{
  "complaint_id": "CMP-DRAFT-2026-001",
  "agent_name": "capa_recommendation_agent",
  "status": "success",
  "confidence": 0.82,
  "capa_recommendations": {
    "containment": [
      {
        "action": "Hold affected batch for QA review",
        "justification": "High-risk appearance defect linked to identified batch"
      }
    ],
    "corrective": [
      {
        "action": "Inspect batch-specific packaging and storage records",
        "justification": "Potential quality drift indicated by discoloration"
      }
    ],
    "preventive": [
      {
        "action": "Increase monitoring frequency for similar product complaints",
        "justification": "Duplicate similarity suggests recurring pattern"
      }
    ]
  },
  "errors": [],
  "warnings": []
}
```

### Failure Cases
- Risk output missing or blocked.
- Recommendations too generic and not tied to evidence.
- Category assignment ambiguity (containment vs corrective).

---

## Agent 9: User Corrections Agent

### Purpose
Apply user-provided corrections to AI outputs and produce an updated final review package.

### Input
- user correction instructions (chat or form edits)
- prior outputs from Agents 3 to 8

### Output
- updated complaint fields
- correction audit entries
- regeneration flags for impacted stages

### Prompt
"You are the User Corrections Agent. Apply explicit user corrections to complaint fields and dependent outputs. Preserve original values in audit entries. Recompute only impacted artifacts and confirm what changed."

### Expected JSON
```json
{
  "complaint_id": "CMP-DRAFT-2026-001",
  "agent_name": "user_corrections_agent",
  "status": "success",
  "confidence": 0.93,
  "corrections": {
    "applied_changes": [
      {
        "field": "batch_lot_number",
        "old_value": "AMX240602",
        "new_value": "BMX240602",
        "reason": "User correction from source document"
      },
      {
        "field": "affected_quantity",
        "old_value": "48 capsules",
        "new_value": "50 kg (2 HDPE Drum)",
        "reason": "User correction from complaint details"
      }
    ],
    "regenerate_required": [
      "risk_classification_agent",
      "summary_generation_agent",
      "duplicate_detection_agent",
      "capa_recommendation_agent"
    ]
  },
  "errors": [],
  "warnings": []
}
```

### Failure Cases
- Correction instruction is ambiguous.
- Correction conflicts with locked/approved fields.
- Correction removes required data causing validation failure.
- Regeneration dependency mapping is incomplete.

---

## Agent 10: Database Save Agent

### Purpose
Persist final complaint record, AI artifacts, and audit trail to PostgreSQL.

### Input
- corrected and validated final complaint package from Agent 9
- all prior agent artifacts

### Output
- save confirmation
- persisted record IDs
- write-audit summary

### Prompt
"You are the Database Save Agent. Persist the final complaint record and associated AI artifacts to PostgreSQL. Ensure transactional integrity and include a save audit summary. Do not modify complaint values during persistence."

### Expected JSON
```json
{
  "complaint_id": "CMP-2026-018",
  "agent_name": "database_save_agent",
  "status": "success",
  "confidence": 1.0,
  "persistence": {
    "database": "postgresql",
    "save_status": "committed",
    "record_ids": {
      "complaint_id": "CMP-2026-018",
      "ai_run_id": "AIRUN-331",
      "risk_assessment_id": "RISK-908"
    },
    "audit_event_count": 12
  },
  "errors": [],
  "warnings": []
}
```

### Failure Cases
- Transaction failure during multi-table writes.
- Unique key conflict on complaint ID.
- Required final approval or required fields missing.
- Audit log write succeeds partially (must rollback).

---

## Agent Handoff Contract
| From Agent | To Agent | Required Handoff Keys |
|---|---|---|
| User Input | PDF Processing | complaint_id, file_reference |
| PDF Processing | Complaint Extraction | complaint_id, extracted_text, quality_flags |
| Complaint Extraction | Validation | complaint_id, extracted_fields, field_confidence |
| Validation | Risk Classification | complaint_id, validated_fields, blocking_issues |
| Risk Classification | Summary Generation | complaint_id, ai_risk_level, rationale |
| Summary Generation | Duplicate Detection | complaint_id, validated_fields, summary |
| Duplicate Detection | CAPA Recommendation | complaint_id, top_candidates, risk_level |
| CAPA Recommendation | User Corrections | complaint_id, capa_recommendations, all prior artifacts |
| User Corrections | Database Save | complaint_id, final_fields, correction_audit, regeneration_results |

## Workflow-Level Failure Policy
| Failure Type | Policy |
|---|---|
| Blocking data issue | Stop downstream execution and return actionable error payload |
| Low-confidence extraction | Continue with warning and require explicit user review |
| Regeneration-required correction | Re-run impacted downstream agents before save |
| Save failure | No partial commit; require full rollback and retry path |

## Final Notes
- This design keeps each step independent and graph-node friendly for LangGraph.
- Prompts and JSON contracts are explicit to reduce agent coupling.
- Human-in-the-loop review remains mandatory before final persistence.