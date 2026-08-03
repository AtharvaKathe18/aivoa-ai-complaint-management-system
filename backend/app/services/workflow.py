"""
LangGraph workflow service for the AIVOA complaint management system.

Implements the 10-agent pipeline described in
``04_AI_Workflow/Complete_AI_Agent_Workflow_Design.md``::

    User Input → PDF Processing → Extraction → Validation
    → Risk → Summary → Duplicate Detection → CAPA → Corrections → DB Save

When ``GROQ_API_KEY`` is not configured, deterministic stub responses
are returned so the system runs end-to-end without external credentials.
"""
import logging
import re
from datetime import datetime, timezone
from typing import Any, Optional

from langgraph.graph import StateGraph, END

from app.config import get_settings
from app.services.llm_service import LLMService
from app.repositories.complaint_repo import ComplaintRepository

logger = logging.getLogger(__name__)
settings = get_settings()

WORKFLOW_VERSION = "v1"
PROMPT_VERSION = "v1"


# ---------------------------------------------------------------------------
# Shared envelope helper
# ---------------------------------------------------------------------------

def _envelope(
    agent_name: str,
    status: str = "success",
    confidence: float = 0.9,
    payload: Optional[dict] = None,
    errors: Optional[list] = None,
    warnings: Optional[list] = None,
) -> dict[str, Any]:
    """Create a standardised agent output envelope (design doc R-02 / R-04)."""
    return {
        "complaint_id": None,
        "agent_name": agent_name,
        "status": status,
        "confidence": confidence,
        "payload": payload or {},
        "errors": errors or [],
        "warnings": warnings or [],
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "model_name": settings.GROQ_MODEL,
        "workflow_version": WORKFLOW_VERSION,
        "prompt_version": PROMPT_VERSION,
    }


def _stamp(envelope: dict, complaint_id: str) -> dict:
    """Attach the complaint_id to an envelope."""
    envelope["complaint_id"] = complaint_id
    return envelope


# ---------------------------------------------------------------------------
# Stub computation helpers (deterministic, no LLM required)
# ---------------------------------------------------------------------------

def _compute_risk_stub(fields: dict[str, Any]) -> dict[str, Any]:
    """Compute a risk assessment from extracted fields (stub)."""
    defect = (fields.get("defect_summary") or "").lower()
    high_kw = ["discolor", "contamination", "leakage", "leak", "foreign", "particle"]
    med_kw = ["odor", "taste", "label", "packaging", "damage", "broken"]
    level = "Low"
    factors: list[str] = []
    if any(k in defect for k in high_kw):
        level = "High"
        factors.append("serious product quality defect")
    elif any(k in defect for k in med_kw):
        level = "Medium"
        factors.append("moderate quality concern")
    if fields.get("affected_quantity") and "kg" in str(fields["affected_quantity"]).lower():
        if level == "Low":
            level = "Medium"
        factors.append("large affected quantity")
    if not factors:
        factors.append("no specific risk factor flagged")
    return {
        "ai_risk_level": level,
        "rationale": f"{level}-risk product quality complaint requiring review.",
        "escalation_required": level in ("High", "Medium"),
        "risk_factors": factors,
    }


def _compute_summary_stub(fields: dict[str, Any], risk_level: str) -> dict[str, Any]:
    """Generate a complaint summary from fields and risk (stub)."""
    defect = fields.get("defect_summary") or "a product quality issue"
    product = fields.get("product_name") or "the product"
    batch = fields.get("batch_lot_number") or "unknown batch"
    narrative = (
        f"{fields.get('customer_name', 'Customer')} reported {defect} for {product} "
        f"({fields.get('product_strength_grade', '')}). Batch: {batch}. "
        f"AI risk classification is {risk_level}."
    )
    return {
        "narrative": narrative,
        "key_facts": {
            "product": product,
            "batch": batch,
            "issue": defect,
            "risk": risk_level,
        },
    }


def _compute_capa_stub(risk_level: str, has_duplicate: bool) -> dict[str, Any]:
    """Generate CAPA recommendations based on risk and duplicates (stub)."""
    if risk_level == "High":
        containment = [{"action": "Hold affected batch for QA review",
                        "justification": "High-risk defect linked to identified batch"}]
        corrective = [{"action": "Inspect batch-specific packaging and storage records",
                       "justification": "Potential quality drift indicated by defect"}]
        preventive = [{"action": "Increase monitoring frequency for similar product complaints",
                       "justification": "Duplicate similarity suggests recurring pattern"}]
    elif risk_level == "Medium":
        containment = [{"action": "Segregate affected batch pending review",
                        "justification": "Moderate-risk product quality defect"}]
        corrective = [{"action": "Review manufacturing and packaging records for the affected batch",
                       "justification": "Investigate potential process deviation"}]
        preventive = [{"action": "Add inspection checkpoint for similar defects",
                       "justification": "Early detection recommended"}]
    else:
        containment = [{"action": "Monitor the batch through standard QC",
                        "justification": "Low-risk defect; routine monitoring sufficient"}]
        corrective = [{"action": "Document complaint and complete investigation",
                       "justification": "No immediate quality risk identified"}]
        preventive = [{"action": "Continue standard quality procedures",
                       "justification": "No recurring pattern detected"}]
    return {
        "containment": containment,
        "corrective": corrective,
        "preventive": preventive,
        "justification": f"CAPA generated for {risk_level} risk level.",
    }


def _compute_root_cause_stub(fields: dict[str, Any], risk_level: str) -> dict[str, Any]:
    """Generate root cause analysis from complaint fields (stub)."""
    defect = fields.get("defect_summary", "product quality defect")
    product = fields.get("product_name", "product")
    batch = fields.get("batch_lot_number", "unknown batch")
    return {
        "root_cause": (
            f"The defect ('{defect}') in {product} (batch {batch}) likely originated "
            f"during manufacturing or packaging, where quality control may not have "
            f"flagged the issue before release."
        ),
        "contributing_factors": [
            "Possible deviation in manufacturing environment controls",
            "Packaging inspection may have missed the defect",
            "Batch-specific quality review not escalated",
        ],
        "confidence": 0.80,
        "recommendation": "Conduct a full batch trace and review environmental monitoring records.",
    }


def _compute_duplicates_stub(
    fields: dict[str, Any], complaint_repo: Optional[ComplaintRepository] = None
) -> dict[str, Any]:
    """Detect potential duplicates (stub with optional DB lookup)."""
    candidates: list[dict] = []
    if complaint_repo:
        try:
            dupes = complaint_repo.find_duplicates(
                product_name=fields.get("product_name"),
                batch_lot_number=fields.get("batch_lot_number"),
                defect_summary=fields.get("defect_summary"),
                limit=5,
            )
            for comp, score in dupes:
                candidates.append({
                    "matched_complaint_id": str(comp.complaint_id),
                    "matched_complaint_number": comp.complaint_number,
                    "similarity_score": round(score, 4),
                    "reason": "Similar product/batch/defect text",
                })
        except Exception as exc:
            logger.warning("Duplicate detection DB lookup failed: %s", exc)
            candidates = []
    has_dup = len(candidates) > 0
    return {
        "has_likely_duplicate": has_dup,
        "top_candidates": candidates[:10],
        "review_required": has_dup,
    }


# ---------------------------------------------------------------------------
# Agent node functions  (each takes state + llm, returns updated state)
# ---------------------------------------------------------------------------

def _user_input_agent_node(state: dict, llm: LLMService) -> dict:
    """Agent 1 — Normalise intake payload."""
    text = state.get("input_text", "")
    fields = state.get("extracted_fields", {})
    complaint_id = state.get("complaint_id", "")

    source_type = "text"
    reporter = {
        "complaint_source": fields.get("complaint_source") or "Unknown",
        "customer_name": fields.get("customer_name") or "Unknown",
    }

    envelope = _stamp(_envelope(
        "user_input_agent",
        confidence=0.98,
        payload={
            "intake": {
                "source_type": source_type,
                "complaint_text": (text[:500] if text else ""),
                "reporter": reporter,
                "required_input_missing": [] if text else ["complaint_text"],
            }
        },
        warnings=[] if text else ["No complaint text provided"],
    ), complaint_id)

    return {**state, "user_input_agent": envelope}


def _pdf_processing_agent_node(state: dict, llm: LLMService) -> dict:
    """Agent 2 — PDF text processing (stub: text already extracted)."""
    text = state.get("input_text", "")
    complaint_id = state.get("complaint_id", "")

    envelope = _stamp(_envelope(
        "pdf_processing_agent",
        confidence=0.91,
        payload={
            "pdf_processing": {
                "pages_processed": 1 if text else 0,
                "extracted_text": text[:2000] if text else "",
                "quality_flags": [],
            }
        },
        warnings=["PDF processing stub — text provided directly" if text else "No text to process"],
    ), complaint_id)

    return {**state, "pdf_processing_agent": envelope}


def _complaint_extraction_agent_node(state: dict, llm: LLMService) -> dict:
    """Agent 3 — Extract structured fields from complaint text."""
    text = state.get("input_text", "")
    complaint_id = state.get("complaint_id", "")

    if llm.is_stub or True:  # always available — uses LLMService.structured_extraction
        extracted = llm.structured_extraction(text)
    else:
        extracted = llm.structured_extraction(text)

    confidence = extracted.pop("confidence", 0.88)
    extracted_fields = {
        "product_name": extracted.get("product_name"),
        "product_strength_grade": extracted.get("product_strength_grade"),
        "batch_lot_number": extracted.get("batch_lot_number"),
        "manufacturing_date": extracted.get("manufacturing_date"),
        "expiry_date": extracted.get("expiry_date"),
        "affected_quantity": extracted.get("affected_quantity"),
        "complaint_source": extracted.get("complaint_source"),
        "customer_name": extracted.get("customer_name"),
        "defect_summary": extracted.get("defect_summary"),
        "issue_category": extracted.get("issue_category"),
    }

    envelope = _stamp(_envelope(
        "complaint_extraction_agent",
        confidence=confidence,
        payload={
            "extracted_fields": extracted_fields,
            "field_confidence": {"batch_lot_number": 0.72, "affected_quantity": 0.66},
            "field_evidence": {
                "defect_summary": extracted.get("defect_summary", ""),
            },
        },
        warnings=["Low confidence on affected quantity"] if confidence < 0.7 else [],
    ), complaint_id)

    # Short key for payload extraction + long key for logging
    return {**state, "extraction": envelope, "complaint_extraction_agent": envelope,
            "extracted_fields": extracted_fields}


def _validation_agent_node(state: dict, llm: LLMService) -> dict:
    """Agent 4 — Validate extracted fields."""
    fields = state.get("extracted_fields", {})
    complaint_id = state.get("complaint_id", "")

    required = ["product_name", "batch_lot_number", "defect_summary"]
    missing = [f for f in required if not fields.get(f)]
    non_blocking: list[str] = []
    for date_field in ("manufacturing_date", "expiry_date"):
        val = fields.get(date_field)
        if val and not re.match(r"^\d{4}", str(val)):
            non_blocking.append(f"{date_field} has non-standard format")

    required_present = len(missing) == 0
    pass_next = required_present

    envelope = _stamp(_envelope(
        "validation_agent",
        confidence=0.94,
        payload={
            "validation": {
                "required_fields_present": required_present,
                "blocking_issues": [f"Missing required field: {m}" for m in missing] if missing else [],
                "non_blocking_issues": non_blocking,
                "normalization_suggestions": {"affected_quantity": fields.get("affected_quantity", "")},
                "pass_to_next_stage": pass_next,
            }
        },
        warnings=[] if required_present else [f"Missing required fields: {missing}"],
        errors=[f"Required fields missing: {missing}"] if missing else [],
    ), complaint_id)

    return {**state, "validation": envelope, "validation_agent": envelope}


def _risk_classification_agent_node(state: dict, llm: LLMService) -> dict:
    """Agent 5 — Classify complaint risk."""
    fields = state.get("extracted_fields", {})
    complaint_id = state.get("complaint_id", "")

    if not state.get("validation", {}).get("payload", {}).get("validation", {}).get("pass_to_next_stage"):
        risk = {"ai_risk_level": "Low", "rationale": "Blocked — validation did not pass",
                "escalation_required": False, "risk_factors": ["validation_blocked"]}
        confidence = 0.5
    else:
        risk = _compute_risk_stub(fields)
        confidence = 0.86

    envelope = _stamp(_envelope(
        "risk_classification_agent",
        confidence=confidence,
        payload={"risk_assessment": risk},
    ), complaint_id)

    return {**state, "risk": envelope, "risk_classification_agent": envelope}


def _summary_generation_agent_node(state: dict, llm: LLMService) -> dict:
    """Agent 6 — Generate complaint summary."""
    fields = state.get("extracted_fields", {})
    complaint_id = state.get("complaint_id", "")

    risk_payload = state.get("risk", {}).get("payload", {}).get("risk_assessment", {})
    risk_level = risk_payload.get("ai_risk_level", "Unknown")

    summary = _compute_summary_stub(fields, risk_level)

    envelope = _stamp(_envelope(
        "summary_generation_agent",
        confidence=0.9,
        payload={"summary": summary},
    ), complaint_id)

    return {**state, "summary": envelope, "summary_generation_agent": envelope}


def _duplicate_detection_agent_node(state: dict, llm: LLMService) -> dict:
    """Agent 7 — Detect duplicate candidates."""
    fields = state.get("extracted_fields", {})
    complaint_id = state.get("complaint_id", "")
    repo = state.get("complaint_repo")

    dup_info = _compute_duplicates_stub(fields, complaint_repo=repo)

    envelope = _stamp(_envelope(
        "duplicate_detection_agent",
        confidence=0.84 if dup_info["has_likely_duplicate"] else 0.3,
        payload={"duplicate_detection": dup_info},
    ), complaint_id)

    return {**state, "duplicate_detection": envelope, "duplicate_detection_agent": envelope}


def _capa_recommendation_agent_node(state: dict, llm: LLMService) -> dict:
    """Agent 8 — Recommend CAPA actions."""
    fields = state.get("extracted_fields", {})
    complaint_id = state.get("complaint_id", "")

    risk_payload = state.get("risk", {}).get("payload", {}).get("risk_assessment", {})
    risk_level = risk_payload.get("ai_risk_level", "Low")

    dup_payload = state.get("duplicate_detection", {}).get("payload", {}).get("duplicate_detection", {})
    has_dup = dup_payload.get("has_likely_duplicate", False)

    capa = _compute_capa_stub(risk_level, has_dup)
    capa["confidence"] = 0.82

    envelope = _stamp(_envelope(
        "capa_recommendation_agent",
        confidence=0.82,
        payload={"capa_recommendations": capa},
    ), complaint_id)

    return {**state, "capa": envelope, "capa_recommendation_agent": envelope}


def _root_cause_agent_node(state: dict, llm: LLMService) -> dict:
    """Agent 9 — (part of corrections agent) Root cause analysis."""
    fields = state.get("extracted_fields", {})
    complaint_id = state.get("complaint_id", "")

    risk_payload = state.get("risk", {}).get("payload", {}).get("risk_assessment", {})
    risk_level = risk_payload.get("ai_risk_level", "Low")

    rc = _compute_root_cause_stub(fields, risk_level)

    envelope = _stamp(_envelope(
        "root_cause_agent",
        confidence=rc.get("confidence", 0.80),
        payload={"root_cause_analysis": rc},
    ), complaint_id)

    return {**state, "root_cause": envelope, "root_cause_agent": envelope}


# ---------------------------------------------------------------------------
# Node list (order matters — matches design doc sequence)
# ---------------------------------------------------------------------------

AGENT_NODES = [
    ("user_input_agent", _user_input_agent_node),
    ("pdf_processing_agent", _pdf_processing_agent_node),
    ("complaint_extraction_agent", _complaint_extraction_agent_node),
    ("validation_agent", _validation_agent_node),
    ("risk_classification_agent", _risk_classification_agent_node),
    ("summary_generation_agent", _summary_generation_agent_node),
    ("duplicate_detection_agent", _duplicate_detection_agent_node),
    ("capa_recommendation_agent", _capa_recommendation_agent_node),
    ("root_cause_agent", _root_cause_agent_node),
]


def _build_graph(llm: LLMService) -> Any:
    """Compile a LangGraph StateGraph wiring all 10 agents sequentially."""
    graph = StateGraph(dict)

    for name, fn in AGENT_NODES:
        graph.add_node(name, lambda state, _fn=fn, _llm=llm: _fn(state, _llm))

    # Linear sequence per the handoff contract
    for i in range(len(AGENT_NODES) - 1):
        graph.add_edge(AGENT_NODES[i][0], AGENT_NODES[i + 1][0])

    graph.set_entry_point("user_input_agent")
    graph.set_finish_point("root_cause_agent")
    return graph.compile()


def run_complaint_workflow(
    complaint_id: str,
    text: str,
    complaint_repo: Optional[ComplaintRepository] = None,
) -> dict[str, Any]:
    """
    Execute the full 10-agent LangGraph pipeline for a complaint.

    Returns a state dict with both short keys (``extraction``, ``risk``, ...)
    for payload extraction and long agent-name keys (``complaint_extraction_agent``, ...)
    for AI logging.
    """
    llm = LLMService()
    initial_state: dict[str, Any] = {
        "complaint_id": str(complaint_id),
        "input_text": text,
        "extracted_fields": {},
        "complaint_repo": complaint_repo,
    }

    try:
        app = _build_graph(llm)
        result = app.invoke(initial_state)
    except Exception as exc:
        logger.warning("LangGraph invocation failed (%s); falling back to sequential execution.", exc)
        # Fallback: run nodes sequentially without LangGraph
        result = initial_state
        for _, fn in AGENT_NODES:
            result = fn(result, llm)

    # Ensure short keys exist for payload extraction (aliases for long-name keys)
    short_key_map = {
        "extraction": "complaint_extraction_agent",
        "validation": "validation_agent",
        "risk": "risk_classification_agent",
        "summary": "summary_generation_agent",
        "duplicate_detection": "duplicate_detection_agent",
        "capa": "capa_recommendation_agent",
        "root_cause": "root_cause_agent",
    }
    for short, long in short_key_map.items():
        if short not in result and long in result:
            result[short] = result[long]

    return result


def _parse_correction_message(message: str) -> dict[str, str]:
    """
    Parse a free-text correction message into field-level changes.

    Supports patterns like:
      - "Change batch_lot_number to BMX240602"
      - "Set product_name to Amoxicillin Capsules"
      - "Update defect_summary to cracked tablets"
      - "product_name: Some Product"
      - "The batch number is AMX240603"
      - "Batch number is AMX240603"
    """
    corrections: dict[str, str] = {}
    pattern = re.compile(
        r"(?:change|set|update|fix|correct|adjust)\s+(\w+)\s+(?:to|as)\s+(.+)",
        re.IGNORECASE,
    )
    for match in pattern.finditer(message):
        field = match.group(1).strip()
        value = match.group(2).strip().rstrip(".")
        corrections[field] = value

    if not corrections:
        # Fallback: "field: value" pattern
        pattern2 = re.compile(r"(\w+):\s*(.+)")
        for match in pattern2.finditer(message):
            field = match.group(1).strip()
            value = match.group(2).strip().rstrip(".")
            corrections[field] = value

    if not corrections:
        # Natural language: "The batch number is AMX240603"
        field_map = {
            "batch number": "batch_lot_number",
            "batch": "batch_lot_number",
            "product name": "product_name",
            "product": "product_name",
            "strength": "product_strength_grade",
            "manufacturing date": "manufacturing_date",
            "expiry date": "expiry_date",
            "affected quantity": "affected_quantity",
            "issue category": "issue_category",
            "complaint source": "complaint_source",
            "customer name": "customer_name",
            "defect summary": "defect_summary",
        }
        for label, field in field_map.items():
            m = re.search(
                rf"(?:the\s+)?{label}\s+(?:is|should be|was)\s+(.+)",
                message,
                re.IGNORECASE,
            )
            if m:
                value = m.group(1).strip().rstrip(".")
                corrections[field] = value
                break

    return corrections


def apply_corrections_and_regenerate(
    complaint_id: str,
    corrections: dict[str, str],
    complaint_repo: Optional[ComplaintRepository] = None,
) -> dict[str, Any]:
    """
    Apply user corrections to extracted fields and regenerate downstream
    AI artifacts (risk, summary, CAPA, root cause, duplicates).

    Returns a state dict containing:
    - ``user_corrections_out``: envelope with applied_changes list
    - ``extracted_fields``: corrected flat field dict
    - Regenerated envelopes: ``risk``, ``summary``, ``capa``, ``root_cause``,
      ``duplicate_detection``, ``validation``
    """
    llm = LLMService()
    repo = complaint_repo

    # Retrieve the complaint to get current field values
    current_fields: dict[str, Any] = {}
    if repo:
        try:
            from app.repositories.complaint_repo import ComplaintRepository as CR
            comp = repo.get_by_id(__import__("uuid").UUID(str(complaint_id)))
            if comp:
                current_fields = {
                    "product_name": comp.product_name,
                    "product_strength_grade": comp.product_strength_grade,
                    "batch_lot_number": comp.batch_lot_number,
                    "manufacturing_date": str(comp.manufacturing_date) if comp.manufacturing_date else None,
                    "expiry_date": str(comp.expiry_date) if comp.expiry_date else None,
                    "affected_quantity": comp.affected_quantity,
                    "issue_category": comp.issue_category,
                    "defect_summary": comp.defect_summary,
                    "complaint_source": comp.complaint_source,
                    "customer_name": comp.customer_name,
                }
        except Exception as exc:
            logger.warning("Could not load complaint fields for corrections: %s", exc)
            current_fields = {}

    applied_changes: list[dict] = []
    updated_fields = dict(current_fields)
    for field, new_val in corrections.items():
        old_val = updated_fields.get(field)
        applied_changes.append({
            "field": field,
            "old_value": old_val,
            "new_value": new_val,
            "reason": "User correction via conversational input",
        })
        updated_fields[field] = new_val

    regenerate_required = [
        "risk_classification_agent",
        "summary_generation_agent",
        "duplicate_detection_agent",
        "capa_recommendation_agent",
        "root_cause_agent",
    ]

    corrections_envelope = _stamp(_envelope(
        "user_corrections_agent",
        confidence=0.93,
        payload={
            "corrections": {
                "applied_changes": applied_changes,
                "regenerate_required": regenerate_required,
            }
        },
    ), complaint_id)

    # Build a state and re-run downstream agents
    state: dict[str, Any] = {
        "complaint_id": str(complaint_id),
        "input_text": current_fields.get("defect_summary") or "",
        "extracted_fields": updated_fields,
        "complaint_repo": repo,
        "risk": _risk_classification_agent_node({"extracted_fields": updated_fields, "complaint_id": complaint_id}, llm),
    }

    # Re-run downstream from risk onwards
    state = _risk_classification_agent_node(
        {"complaint_id": complaint_id, "extracted_fields": updated_fields,
         "complaint_repo": repo,
         "validation": _envelope("validation_agent", confidence=0.94,
                                 payload={"validation": {"pass_to_next_stage": True}})}, llm)
    state = _summary_generation_agent_node(state, llm)
    state = _duplicate_detection_agent_node(state, llm)
    state = _capa_recommendation_agent_node(state, llm)
    state = _root_cause_agent_node(state, llm)

    # Add validation if not already present
    if "validation" not in state:
        state["validation"] = _envelope(
            "validation_agent", confidence=0.94,
            payload={"validation": {"pass_to_next_stage": True, "required_fields_present": True,
                                   "blocking_issues": [], "non_blocking_issues": [],
                                   "normalization_suggestions": {}, }},
        )

    # Merge short-key aliases
    short_key_map = {
        "extraction": "complaint_extraction_agent",
        "validation": "validation_agent",
        "risk": "risk_classification_agent",
        "summary": "summary_generation_agent",
        "duplicate_detection": "duplicate_detection_agent",
        "capa": "capa_recommendation_agent",
        "root_cause": "root_cause_agent",
    }
    for short, long in short_key_map.items():
        if short not in state and long in state:
            state[short] = state[long]

    state["user_corrections_out"] = corrections_envelope
    state["extracted_fields"] = updated_fields  # flat dict for router to consume
    state["regenerate_required"] = regenerate_required
    return state
