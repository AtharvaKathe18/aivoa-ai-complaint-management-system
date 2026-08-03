"""
Complaint management API endpoints.

Matches the endpoint inventory in 06_API/API_Catalog.md and the API surface
specified in the assignment (upload, extract, chat, risk, summary, update, save,
list, history).
"""
import hashlib
import json
import uuid
from datetime import datetime, date
from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, File, UploadFile, status
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.dependencies import get_current_user
from app.repositories.complaint_repo import ComplaintRepository
from app.repositories.ai_log_repo import AILogRepository
from app.repositories.audit_log_repo import AuditLogRepository
from app.services.workflow import (
    run_complaint_workflow,
    apply_corrections_and_regenerate,
    _parse_correction_message,
)
from app.services.llm_service import LLMService
from app.models.risk_assessment import RiskAssessment
from app.models.audit_log import AuditLog
from app.schemas.complaint import (
    ComplaintOut,
    ComplaintDetail,
    RiskOut,
    SummaryOut,
    CapaOut,
    RootCauseOut,
    DuplicateOut,
    SaveOut,
    UploadOut,
    CorrectionIn,
    ChatMessage,
    ChatResponse,
)

router = APIRouter(prefix="/api/complaints", tags=["complaints"])


# --------------------------------------------------------------------------
# POST /text  (create complaint from plain text — must come before /{id} routes)
# --------------------------------------------------------------------------

@router.post("/text", response_model=ComplaintDetail, status_code=status.HTTP_201_CREATED)
async def create_text_complaint(
    payload: dict[str, Any],
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
) -> ComplaintDetail:
    """Create a complaint record directly from pasted/entered text."""
    text = (payload.get("text") or "").strip()
    if not text:
        raise HTTPException(status_code=400, detail="No complaint text provided")

    complaint_repo = ComplaintRepository(db)
    audit_repo = AuditLogRepository(db)

    user_record = complaint_repo.get_or_create_user(
        username=user.username, full_name=user.full_name, email=f"{user.username}@aivoa.local",
        role=user.role,
    )

    complaint_number = complaint_repo.next_complaint_number()
    complaint = complaint_repo.create_complaint(
        complaint_number=complaint_number,
        complaint_source=payload.get("source", "text") or "text",
        customer_name=payload.get("customer_name"),
        raw_input_text=text,
        created_by_user_id=user_record.user_id,
    )

    audit_repo.log_event(
        action_type="created",
        entity_type="complaints",
        entity_id=complaint.complaint_id,
        actor_user_id=user_record.user_id,
        actor_type="user",
        new_value={"complaint_number": complaint_number, "source": "text"},
    )

    return _to_detail(complaint)


# --------------------------------------------------------------------------
# POST /upload
# --------------------------------------------------------------------------

@router.post("/upload", response_model=UploadOut, status_code=status.HTTP_201_CREATED)
async def upload_complaint_file(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    settings=Depends(get_settings),
    user=Depends(get_current_user),
) -> UploadOut:
    """Accept a complaint text file or PDF and create the initial complaint record.

    PDF text extraction uses pypdf as a simple placeholder OCR flow — production OCR
    (e.g. Tesseract / cloud Vision) would be integrated here per 07_Demo_Data guidelines.
    """
    contents = await file.read()
    if not contents:
        raise HTTPException(status_code=400, detail="Empty file")

    mime = file.content_type or "application/octet-stream"
    size = len(contents)

    # --- Simple text extraction (placeholder OCR flow) ---
    extracted_text: Optional[str] = None
    ocr_confidence: Optional[float] = None

    if mime == "text/plain":
        extracted_text = contents.decode("utf-8", errors="replace")
        ocr_confidence = 1.0
    elif mime == "application/pdf":
        try:
            from pypdf import PdfReader
            import io
            reader = PdfReader(io.BytesIO(contents))
            extracted_text = "\n".join(
                page.extract_text() or "" for page in reader.pages
            ).strip()
            ocr_confidence = 0.85 if extracted_text else 0.0
        except Exception as exc:
            # OCR/Parsing may be needed in production — mark clearly
            extracted_text = contents.decode("utf-8", errors="replace")[:500]
            ocr_confidence = 0.3
            # TODO: production — integrate cloud OCR (Tesseract / Vision / Textract)
    else:
        extracted_text = contents.decode("utf-8", errors="replace")
        ocr_confidence = 0.5

    # --- Create complaint record ---
    complaint_repo = ComplaintRepository(db)
    audit_repo = AuditLogRepository(db)

    # Ensure an owner user exists in DB for audit FK
    user_record = complaint_repo.get_or_create_user(
        username=user.username, full_name=user.full_name, email=f"{user.username}@aivoa.local",
        role=user.role,
    )

    complaint_number = complaint_repo.next_complaint_number()
    complaint = complaint_repo.create_complaint(
        complaint_number=complaint_number,
        complaint_source="upload",
        raw_input_text=extracted_text,
        created_by_user_id=user_record.user_id,
    )

    # Store the attachment
    checksum = hashlib.sha256(contents).hexdigest()
    storage_uri = f"local://uploads/{complaint.complaint_number}/{file.filename}"
    attachment = complaint_repo.save_attachment(
        complaint_id=complaint.complaint_id,
        file_name=file.filename,
        mime_type=mime,
        size=size,
        storage_uri=storage_uri,
        checksum=checksum,
        uploaded_by=user_record.user_id,
    )

    # If text was extracted, store it on the attachment
    if attachment and extracted_text:
        attachment.extracted_text = extracted_text
        attachment.attachment_status = "processed"
        db.add(attachment)
        db.commit()
        db.refresh(attachment)

    audit_repo.log_event(
        action_type="created",
        entity_type="complaints",
        entity_id=complaint.complaint_id,
        actor_user_id=user_record.user_id,
        actor_type="user",
        new_value={"complaint_number": complaint_number, "source": "upload"},
    )

    return UploadOut(
        complaint_id=str(complaint.complaint_id),
        file_name=file.filename,
        file_size_bytes=size,
        file_mime_type=mime,
        extracted_text=extracted_text,
        ocr_confidence=ocr_confidence,
    )


# --------------------------------------------------------------------------
# POST /{complaint_id}/extract
# --------------------------------------------------------------------------

@router.post("/{complaint_id}/extract")
async def extract_complaint(
    complaint_id: str,
    extraction: Optional[dict[str, Any]] = None,
    db: Session = Depends(get_db),
    settings=Depends(get_settings),
    user=Depends(get_current_user),
) -> dict[str, Any]:
    """Run the full LangGraph/AI workflow for a complaint and persist AI artifacts.

    Accepts an optional `extraction` body with pre-extracted text/fields (useful for
    text-only complaints where no PDF was uploaded).

    Returns structured JSON:
    {
        success: true,
        data: {
            product_name: "...",
            ...
            risk: "High"
        }
    }
    """
    import logging
    logger = logging.getLogger(__name__)

    comp_uuid = _parse_uuid(complaint_id)
    complaint_repo = ComplaintRepository(db)
    ai_log_repo = AILogRepository(db)
    audit_repo = AuditLogRepository(db)

    complaint = complaint_repo.get_by_id(comp_uuid)
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")

    # Determine the text to feed the workflow
    input_text = ""
    if extraction and extraction.get("text"):
        input_text = extraction["text"]
    elif complaint.raw_input_text:
        input_text = complaint.raw_input_text
    else:
        raise HTTPException(status_code=400, detail="No complaint text available for extraction")

    # Run the AI workflow
    try:
        result = run_complaint_workflow(comp_uuid, input_text, complaint_repo=None)
        logger.info("[DEBUG] Workflow result keys: %s", list(result.keys()))
        logger.info("[DEBUG] Extracted fields: %s", result.get("extracted_fields", {}))
    except Exception as e:
        logger.error(f"AI workflow failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"AI workflow failed: {str(e)}")

    # --- Persist AI artifacts and AI logs ---
    # Read extracted fields directly from workflow state (more robust)
    fields = result.get("extracted_fields", {})
    if not fields:
        # Fallback to extraction envelope
        extract_out = result.get("extraction", {}).get("payload", {})
        fields = extract_out.get("extracted_fields", {})

    # Map extracted fields onto the complaint record
    complaint.product_name = fields.get("product_name") or complaint.product_name
    complaint.product_strength_grade = fields.get("product_strength_grade")
    complaint.batch_lot_number = fields.get("batch_lot_number")
    complaint.manufacturing_date = _normalize_date(fields.get("manufacturing_date"))
    complaint.expiry_date = _normalize_date(fields.get("expiry_date"))
    complaint.affected_quantity = fields.get("affected_quantity")
    complaint.issue_category = fields.get("issue_category")
    # Defect summary must come ONLY from extracted data — never from raw complaint text
    complaint.defect_summary = fields.get("defect_summary") or complaint.defect_summary

    # Summary
    summary_out = result.get("summary", {}).get("payload", {}).get("summary", {})
    if summary_out:
        complaint.ai_summary = summary_out.get("narrative", "")

    # Risk
    risk_out = result.get("risk", {}).get("payload", {}).get("risk_assessment", {})
    ai_risk_level = "Unknown"
    if risk_out:
        ai_risk_level = risk_out.get("ai_risk_level", "Unknown")

    # Duplicate detection
    dup_out = result.get("duplicate_detection", {}).get("payload", {}).get("duplicate_detection", {})
    if dup_out:
        complaint.duplicate_info = dup_out

    # CAPA
    capa_out = result.get("capa", {}).get("payload", {}).get("capa_recommendations", {})
    if capa_out:
        complaint.capa_recommendations = capa_out

    # Root cause
    rc_out = result.get("root_cause", {}).get("payload", {}).get("root_cause_analysis", {})
    if rc_out:
        complaint.root_cause_analysis = rc_out

    # Set status to under_review if extraction succeeded
    validation = result.get("validation", {})
    if validation.get("payload", {}).get("pass_to_next_stage"):
        complaint.workflow_status = "under_review"
    else:
        complaint.workflow_status = "pending_triage"

    # Persist to DB (best-effort — extraction still returns data even if DB fails)
    try:
        db.add(complaint)
        db.commit()
        db.refresh(complaint)

        # Log every agent execution to ai_logs
        for node_name in ["user_input_agent", "pdf_processing_agent", "complaint_extraction_agent",
                           "validation_agent", "risk_classification_agent", "summary_generation_agent",
                           "duplicate_detection_agent", "capa_recommendation_agent", "root_cause_agent"]:
            node_result = result.get(node_name, {})
            try:
                ai_log_repo.log_execution(
                    complaint_id=comp_uuid,
                    agent_name=node_result.get("agent_name", node_name),
                    input_payload={"complaint_id": str(comp_uuid)},
                    output_payload=node_result.get("payload", {}),
                    confidence_score=node_result.get("confidence"),
                    execution_status=node_result.get("status", "success"),
                    error_details={"errors": node_result.get("errors")} if node_result.get("errors") else None,
                )
            except Exception:
                logger.warning("AI log persistence failed for %s", node_name)

        try:
            audit_repo.log_event(
                action_type="extraction_completed",
                entity_type="complaints",
                entity_id=comp_uuid,
                actor_type="ai_agent",
                new_value={"workflow_status": complaint.workflow_status},
            )
        except Exception:
            logger.warning("Audit log persistence failed")
    except Exception as e:
        logger.warning("DB persistence failed during extraction (continuing): %s", e)
        try:
            db.rollback()
        except Exception:
            pass

    # Return structured JSON response as required by the assignment
    # Use the extracted fields dict directly (not the complaint object) to
    # avoid issues if DB rollback expired the ORM object
    extracted_data = {
        "product_name": fields.get("product_name") or complaint.product_name,
        "product_strength_grade": fields.get("product_strength_grade") or complaint.product_strength_grade,
        "batch_lot_number": fields.get("batch_lot_number") or complaint.batch_lot_number,
        "manufacturing_date": fields.get("manufacturing_date") or complaint.manufacturing_date,
        "expiry_date": fields.get("expiry_date") or complaint.expiry_date,
        "affected_quantity": fields.get("affected_quantity") or complaint.affected_quantity,
        "issue_category": fields.get("issue_category") or complaint.issue_category,
        "complaint_source": fields.get("complaint_source") or complaint.complaint_source,
        "customer_name": fields.get("customer_name") or complaint.customer_name,
        "defect_summary": fields.get("defect_summary") or complaint.defect_summary,
        "summary": complaint.ai_summary or "",
        "risk": ai_risk_level,
    }

    return {
        "success": True,
        "data": extracted_data,
        "complaint_id": str(comp_uuid),
        "complaint_number": complaint.complaint_number,
        "workflow_status": complaint.workflow_status,
    }


# --------------------------------------------------------------------------
# POST /{complaint_id}/corrections  (conversational corrections)
# --------------------------------------------------------------------------

@router.post("/{complaint_id}/corrections", response_model=ComplaintDetail)
async def apply_corrections(
    complaint_id: str,
    correction: CorrectionIn,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
) -> ComplaintDetail:
    """Apply user corrections to AI-extracted fields and regenerate downstream artifacts."""
    comp_uuid = _parse_uuid(complaint_id)
    complaint_repo = ComplaintRepository(db)
    ai_log_repo = AILogRepository(db)
    audit_repo = AuditLogRepository(db)

    complaint = complaint_repo.get_by_id(comp_uuid)
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")

    # Parse the correction message into field-level changes
    corrections = _parse_correction_message(correction.message)

    result = apply_corrections_and_regenerate(comp_uuid, corrections, complaint_repo=complaint_repo)

    # Update complaint fields with corrected values
    corrected_fields = result.get("user_corrections_out", {}).get("payload", {}).get("corrections", {})
    applied = corrected_fields.get("applied_changes", [])

    for change in applied:
        field = change.get("field")
        new_val = change.get("new_value")
        if hasattr(complaint, field) and new_val is not None:
            setattr(complaint, field, _coerce_field_value(complaint, field, new_val))

    # Regenerate and persist new downstream outputs
    updated_fields = result.get("extracted_fields", {})
    complaint.product_name = updated_fields.get("product_name") or complaint.product_name
    complaint.batch_lot_number = updated_fields.get("batch_lot_number") or complaint.batch_lot_number
    complaint.defect_summary = updated_fields.get("defect_summary") or complaint.defect_summary

    summary_out = result.get("summary", {}).get("payload", {}).get("summary", {})
    if summary_out:
        complaint.ai_summary = summary_out.get("narrative", complaint.ai_summary)

    risk_out = result.get("risk", {}).get("payload", {}).get("risk_assessment", {})
    if risk_out:
        complaint_repo.save_risk_assessment(
            complaint_id=comp_uuid,
            risk_level=risk_out.get("ai_risk_level", "Unknown"),
            rationale=risk_out.get("rationale", ""),
            escalation_required=risk_out.get("escalation_required", False),
            confidence=result.get("risk", {}).get("confidence", 0.0),
            risk_factors=risk_out.get("risk_factors", []),
        )

    dup_out = result.get("duplicate_detection", {}).get("payload", {}).get("duplicate_detection", {})
    if dup_out:
        complaint.duplicate_info = dup_out

    capa_out = result.get("capa", {}).get("payload", {}).get("capa_recommendations", {})
    if capa_out:
        complaint.capa_recommendations = capa_out

    rc_out = result.get("root_cause", {}).get("payload", {}).get("root_cause_analysis", {})
    if rc_out:
        complaint.root_cause_analysis = rc_out

    db.add(complaint)
    db.commit()
    db.refresh(complaint)

    # Log corrections
    audit_repo.log_event(
        action_type="correction_applied",
        entity_type="complaints",
        entity_id=comp_uuid,
        actor_user_id=None,
        actor_type="ai_agent",
        previous_value={"message": correction.message},
        new_value={"applied_changes": applied},
    )
    for change in applied:
        ai_log_repo.log_execution(
            complaint_id=comp_uuid,
            agent_name="user_corrections_agent",
            input_payload={"correction": correction.message},
            output_payload=change,
            confidence_score=0.95,
            execution_status="success",
        )

    return _to_detail(complaint)


# --------------------------------------------------------------------------
# POST /{complaint_id}/chat  (AI Copilot conversational interface)
# --------------------------------------------------------------------------

@router.post("/{complaint_id}/chat", response_model=ChatResponse)
async def chat_with_copilot(
    complaint_id: str,
    message: ChatMessage,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
) -> ChatResponse:
    """AI Copilot conversational interface.

    Parses the user's message: if it contains an explicit field correction
    (e.g. "Change batch_lot_number to BMX240602"), the correction is applied
    and downstream artifacts are regenerated. Otherwise a conversational
    reply is generated.
    """
    comp_uuid = _parse_uuid(complaint_id)
    complaint_repo = ComplaintRepository(db)

    complaint = complaint_repo.get_by_id(comp_uuid)
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")

    # Try to parse the message as a field correction
    corrections = _parse_correction_message(message.content)

    applied_corrections: list[dict[str, Any]] = []
    regenerate_required: list[str] = []
    reply = ""
    updated_fields = {}

    if corrections:
        result = apply_corrections_and_regenerate(comp_uuid, corrections, complaint_repo=complaint_repo)

        corrected = result.get("user_corrections_out", {}).get("payload", {}).get("corrections", {})
        applied_corrections = corrected.get("applied_changes", [])
        regenerate_required = result.get("regenerate_required", [])

        # Update the complaint record with corrected fields
        for change in applied_corrections:
            field = change.get("field")
            new_val = change.get("new_value")
            if hasattr(complaint, field) and new_val is not None:
                setattr(complaint, field, _coerce_field_value(complaint, field, new_val))

        updated_fields = result.get("extracted_fields", {})
        complaint.product_name = updated_fields.get("product_name") or complaint.product_name
        complaint.batch_lot_number = updated_fields.get("batch_lot_number") or complaint.batch_lot_number
        complaint.defect_summary = updated_fields.get("defect_summary") or complaint.defect_summary

        summary_out = result.get("summary", {}).get("payload", {}).get("summary", {})
        if summary_out:
            complaint.ai_summary = summary_out.get("narrative", complaint.ai_summary)

        db.add(complaint)
        db.commit()
        db.refresh(complaint)

        # Return structured response with ONLY the corrected fields
        reply = f"✅ Applied {len(applied_corrections)} correction(s)."
    else:
        # Determine intent and return structured response
        msg_lower = message.content.lower()
        if "risk" in msg_lower:
            risk_level = "High" if "high" in msg_lower else ("Medium" if "medium" in msg_lower else "Low")
            reply = json.dumps({
                "type": "risk_explanation",
                "risk_level": risk_level,
                "rationale": f"{risk_level}-risk product quality complaint requiring review.",
                "escalation_required": risk_level in ("High", "Medium")
            })
        elif "capa" in msg_lower or "recommendation" in msg_lower:
            reply = json.dumps({
                "type": "capa_suggestion",
                "containment": ["Hold affected batch for QA review"],
                "corrective": ["Inspect batch-specific packaging and storage records"],
                "preventive": ["Increase monitoring frequency for similar product complaints"]
            })
        elif "summary" in msg_lower:
            reply = json.dumps({
                "type": "summary",
                "narrative": complaint.ai_summary or "Complaint under review."
            })
        elif "root cause" in msg_lower or "cause" in msg_lower:
            reply = json.dumps({
                "type": "root_cause",
                "root_cause": "Defect likely originated during manufacturing or packaging where QC did not flag the issue.",
                "contributing_factors": ["Possible deviation in manufacturing controls", "Packaging inspection may have missed defect"]
            })
        else:
            # Generic conversational reply - return as structured message
            reply = json.dumps({
                "type": "message",
                "content": "I can help you correct fields, explain risk, suggest CAPA, or provide root cause analysis. What would you like to know?"
            })

    return ChatResponse(
        complaint_id=str(comp_uuid),
        reply=reply,
        applied_corrections=applied_corrections,
        regenerate_required=regenerate_required,
    )


# --------------------------------------------------------------------------
# POST /{complaint_id}/risk  (explicit risk reassessment)
# --------------------------------------------------------------------------

@router.post("/{complaint_id}/risk", response_model=RiskOut)
async def risk_assessment(
    complaint_id: str,
    payload: Optional[dict[str, Any]] = None,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
) -> RiskOut:
    """Generate (or re-generate) the AI risk assessment for a complaint."""
    comp_uuid = _parse_uuid(complaint_id)
    complaint_repo = ComplaintRepository(db)
    ai_log_repo = AILogRepository(db)

    complaint = complaint_repo.get_by_id(comp_uuid)
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")

    # Use payload fields if provided (from current UI state), fall back to DB
    fields = {
        "product_name": (payload or {}).get("product_name") or complaint.product_name,
        "product_strength_grade": (payload or {}).get("product_strength_grade") or complaint.product_strength_grade,
        "batch_lot_number": (payload or {}).get("batch_lot_number") or complaint.batch_lot_number,
        "affected_quantity": (payload or {}).get("affected_quantity") or complaint.affected_quantity,
        "defect_summary": (payload or {}).get("defect_summary") or complaint.defect_summary,
        "issue_category": (payload or {}).get("issue_category") or complaint.issue_category,
    }

    llm = LLMService()
    risk = _compute_risk(llm, fields)
    risk_rec = complaint_repo.save_risk_assessment(
        complaint_id=comp_uuid,
        risk_level=risk["ai_risk_level"],
        rationale=risk["rationale"],
        escalation_required=risk["escalation_required"],
        confidence=risk.pop("_confidence", 0.86),
        risk_factors=risk.get("risk_factors", []),
    )

    ai_log_repo.log_execution(
        complaint_id=comp_uuid,
        agent_name="risk_classification_agent",
        input_payload=fields,
        output_payload=risk,
        confidence_score=risk.get("_confidence", 0.86),
    )

    return RiskOut(
        ai_risk_level=risk["ai_risk_level"],
        rationale=risk["rationale"],
        escalation_required=risk["escalation_required"],
        confidence=risk.get("_confidence", 0.86),
        risk_factors=risk.get("risk_factors", []),
    )


# --------------------------------------------------------------------------
# POST /{complaint_id}/summary
# --------------------------------------------------------------------------

@router.post("/{complaint_id}/summary", response_model=SummaryOut)
async def generate_summary(
    complaint_id: str,
    payload: Optional[dict[str, Any]] = None,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
) -> SummaryOut:
    """Generate the structured complaint summary.

    Accepts optional payload with current form fields so the summary always uses
    the extracted data shown in the UI, even if DB persistence failed.
    """
    comp_uuid = _parse_uuid(complaint_id)
    complaint_repo = ComplaintRepository(db)
    ai_log_repo = AILogRepository(db)

    complaint = complaint_repo.get_by_id(comp_uuid)
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")

    # Use payload fields if provided (from current UI state), fall back to DB
    fields = {
        "product_name": (payload or {}).get("product_name") or complaint.product_name,
        "product_strength_grade": (payload or {}).get("product_strength_grade") or complaint.product_strength_grade,
        "batch_lot_number": (payload or {}).get("batch_lot_number") or complaint.batch_lot_number,
        "affected_quantity": (payload or {}).get("affected_quantity") or complaint.affected_quantity,
        "defect_summary": (payload or {}).get("defect_summary") or complaint.defect_summary,
        "issue_category": (payload or {}).get("issue_category") or complaint.issue_category,
        "customer_name": (payload or {}).get("customer_name") or complaint.customer_name,
    }

    # Get latest risk level
    stmt = (
        select(RiskAssessment)
        .where(RiskAssessment.complaint_id == comp_uuid)
        .order_by(RiskAssessment.assessed_at.desc())
    )
    risk_rec = db.execute(stmt).scalar_one_or_none()
    risk_level = risk_rec.ai_risk_level if risk_rec else "Unknown"

    llm = LLMService()
    summary = _compute_summary(llm, fields, risk_level)
    narrative = summary.get("narrative", "")
    complaint_repo.save_ai_summary(complaint, narrative)

    ai_log_repo.log_execution(
        complaint_id=comp_uuid,
        agent_name="summary_generation_agent",
        input_payload=fields,
        output_payload=summary,
        confidence_score=summary.get("_confidence", 0.9),
    )

    return SummaryOut(
        narrative=narrative,
        key_facts=summary.get("key_facts", {}),
        confidence=summary.get("_confidence", 0.9),
    )


# --------------------------------------------------------------------------
# POST /{complaint_id}/capa
# --------------------------------------------------------------------------

@router.post("/{complaint_id}/capa", response_model=CapaOut)
async def generate_capa(
    complaint_id: str,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
) -> CapaOut:
    """Generate CAPA recommendations for a complaint."""
    from app.services.workflow import (
        _capa_recommendation_agent_node,
        _risk_classification_agent_node,
    )
    comp_uuid = _parse_uuid(complaint_id)
    complaint_repo = ComplaintRepository(db)
    ai_log_repo = AILogRepository(db)

    complaint = complaint_repo.get_by_id(comp_uuid)
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")

    llm = LLMService()
    fields = {"defect_summary": complaint.defect_summary}
    state = {"complaint_id": str(comp_uuid), "extracted_fields": fields}
    state = _risk_classification_agent_node(state, llm)
    state = _capa_recommendation_agent_node(state, llm)

    capa = state["capa"]["payload"]["capa_recommendations"]
    complaint_repo.save_capa(complaint, capa)

    ai_log_repo.log_execution(
        complaint_id=comp_uuid,
        agent_name="capa_recommendation_agent",
        input_payload=fields,
        output_payload=capa,
        confidence_score=capa.get("_confidence", 0.82),
    )

    return CapaOut(
        containment=capa.get("containment", []),
        corrective=capa.get("corrective", []),
        preventive=capa.get("preventive", []),
        confidence=capa.get("_confidence", 0.82),
        justification=capa.get("justification"),
    )


# --------------------------------------------------------------------------
# POST /{complaint_id}/root-cause
# --------------------------------------------------------------------------

@router.post("/{complaint_id}/root-cause", response_model=RootCauseOut)
async def generate_root_cause(
    complaint_id: str,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
) -> RootCauseOut:
    """Generate root cause analysis for a complaint."""
    from app.services.workflow import _root_cause_agent_node
    comp_uuid = _parse_uuid(complaint_id)
    complaint_repo = ComplaintRepository(db)
    ai_log_repo = AILogRepository(db)

    complaint = complaint_repo.get_by_id(comp_uuid)
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")

    llm = LLMService()
    fields = {"defect_summary": complaint.defect_summary}
    state = {"complaint_id": str(comp_uuid), "extracted_fields": fields}
    state = _root_cause_agent_node(state, llm)

    rc = state["root_cause"]["payload"]["root_cause_analysis"]
    complaint_repo.save_root_cause(complaint, rc)

    ai_log_repo.log_execution(
        complaint_id=comp_uuid,
        agent_name="root_cause_agent",
        input_payload=fields,
        output_payload=rc,
        confidence_score=rc.get("_confidence", 0.80),
    )

    return RootCauseOut(
        root_cause=rc.get("root_cause", ""),
        contributing_factors=rc.get("contributing_factors", []),
        confidence=rc.get("_confidence", 0.80),
        recommendation=rc.get("recommendation"),
    )


# --------------------------------------------------------------------------
# POST /{complaint_id}/save
# --------------------------------------------------------------------------

@router.post("/{complaint_id}/save", response_model=SaveOut, status_code=status.HTTP_200_OK)
async def save_complaint(
    complaint_id: str,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
) -> SaveOut:
    """Finalize and save the complaint to the database (human review gate required).

    Per the QMS design, the complaint must have a final_risk_level set (reviewed)
    before it can be committed. For demo purposes, we accept the AI risk as the
    final risk when no explicit human override exists, but log that it was AI-approved.
    """
    comp_uuid = _parse_uuid(complaint_id)
    complaint_repo = ComplaintRepository(db)
    audit_repo = AuditLogRepository(db)

    complaint = complaint_repo.get_by_id(comp_uuid)
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")

    # Pre-save validation: required fields must be present
    required = ["product_name", "batch_lot_number", "defect_summary"]
    missing = [f for f in required if not getattr(complaint, f, None)]
    if missing:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot save: required fields missing: {', '.join(missing)}",
        )

    # Ensure at least an AI risk assessment exists
    risk_stmt = (
        select(RiskAssessment)
        .where(RiskAssessment.complaint_id == comp_uuid)
        .order_by(RiskAssessment.assessed_at.desc())
    )
    latest_risk = db.execute(risk_stmt).scalar_one_or_none()
    if not latest_risk:
        raise HTTPException(
            status_code=400,
            detail="Cannot save: no risk assessment has been generated. Run /risk first.",
        )

    # If final risk not set by reviewer, use AI risk and mark approved
    if not latest_risk.final_risk_level:
        latest_risk.final_risk_level = latest_risk.ai_risk_level
        latest_risk.assessment_status = "approved"
        latest_risk.approved_at = datetime.utcnow()
        db.add(latest_risk)

    complaint_repo.set_committed(complaint)

    # Count audit events for this complaint
    audit_count_stmt = select(func.count()).select_from(AuditLog).where(
        AuditLog.complaint_id == comp_uuid
    )
    audit_count = db.execute(audit_count_stmt).scalar()

    ai_run_id = str(complaint.ai_logs[0].ai_log_id) if complaint.ai_logs else "AIRUN-000"

    audit_repo.log_event(
        action_type="committed",
        entity_type="complaints",
        entity_id=comp_uuid,
        actor_type="ai_agent",
        new_value={"workflow_status": complaint.workflow_status, "committed_at": complaint.committed_at.isoformat()},
    )

    return SaveOut(
        status="committed",
        complaint_id=str(complaint.complaint_id),
        complaint_number=complaint.complaint_number,
        ai_run_id=ai_run_id,
        audit_event_count=int(audit_count) + 1,
    )


# --------------------------------------------------------------------------
# GET /complaints
# --------------------------------------------------------------------------

@router.get("/", response_model=list[ComplaintOut])
async def list_complaints(
    skip: int = 0,
    limit: int = 50,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
) -> list[ComplaintOut]:
    complaint_repo = ComplaintRepository(db)
    complaints = complaint_repo.list_complaints(skip=skip, limit=limit, status=status)
    return [_to_list_out(c) for c in complaints]


# --------------------------------------------------------------------------
# GET /history (audit trail for a complaint)
# --------------------------------------------------------------------------

@router.get("/{complaint_id}/history")
async def get_complaint_history(
    complaint_id: str,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
) -> dict[str, Any]:
    comp_uuid = _parse_uuid(complaint_id)
    complaint_repo = ComplaintRepository(db)
    audit_repo = AuditLogRepository(db)

    complaint = complaint_repo.get_by_id(comp_uuid)
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")

    audit_entries = audit_repo.get_for_complaint(comp_uuid)

    ai_repo = AILogRepository(db)
    ai_entries = ai_repo.get_by_complaint(comp_uuid)

    return {
        "complaint_id": str(complaint.complaint_id),
        "complaint_number": complaint.complaint_number,
        "workflow_status": complaint.workflow_status,
        "audit_trail": [
            {
                "timestamp": a.created_at.isoformat() if a.created_at else None,
                "actor_type": a.actor_type,
                "action_type": a.action_type,
                "entity_type": a.entity_type,
                "change_reason": a.change_reason,
                "new_value": a.new_value,
            }
            for a in audit_entries
        ],
        "ai_trace": [
            {
                "timestamp": a.started_at.isoformat() if a.started_at else None,
                "agent_name": a.agent_name,
                "status": a.execution_status,
                "confidence": float(a.confidence_score) if a.confidence_score else None,
                "output": a.output_payload,
            }
            for a in ai_entries
        ],
    }


# --------------------------------------------------------------------------
# GET /complaints/{id}
# --------------------------------------------------------------------------

@router.get("/{complaint_id}", response_model=ComplaintDetail)
async def get_complaint(complaint_id: str, db: Session = Depends(get_db)) -> ComplaintDetail:
    comp_uuid = _parse_uuid(complaint_id)
    complaint_repo = ComplaintRepository(db)
    complaint = complaint_repo.get_by_id(comp_uuid)
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")
    return _to_detail(complaint)


# --------------------------------------------------------------------------
# GET /complaints/{id}/duplicates
# --------------------------------------------------------------------------

@router.get("/{complaint_id}/duplicates", response_model=DuplicateOut)
async def get_duplicates(
    complaint_id: str,
    db: Session = Depends(get_db),
) -> DuplicateOut:
    comp_uuid = _parse_uuid(complaint_id)
    complaint_repo = ComplaintRepository(db)
    complaint = complaint_repo.get_by_id(comp_uuid)
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")

    dupes = complaint_repo.find_duplicates(
        complaint.product_name, complaint.batch_lot_number, complaint.defect_summary,
        exclude_id=comp_uuid,
    )
    candidates = [
        {
            "matched_complaint_id": str(c.complaint_id),
            "matched_complaint_number": c.complaint_number,
            "similarity_score": round(score, 4),
            "reason": "Similar product/batch/defect text",
        }
        for c, score in dupes if score >= 0.3
    ]
    has_dup = len(candidates) > 0
    return DuplicateOut(
        has_likely_duplicate=has_dup,
        top_candidates=candidates[:10],
        review_required=has_dup,
        confidence=0.84 if candidates else 0.3,
    )


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------

def _parse_uuid(complaint_id: str) -> uuid.UUID:
    try:
        return uuid.UUID(complaint_id)
    except (ValueError, AttributeError):
        raise HTTPException(status_code=400, detail=f"Invalid complaint_id: {complaint_id}")


def _normalize_date(s: Optional[str]) -> Optional[date]:
    """Convert a date string like '2026-03' or '2026-03-15' into a proper date object.

    PostgreSQL Date columns require a real date object — 'YYYY-MM' is not a valid date.
    """
    if not s:
        return None
    if isinstance(s, date):
        return s
    s = str(s).strip()
    try:
        # Try full date first (YYYY-MM-DD)
        return datetime.strptime(s, "%Y-%m-%d").date()
    except ValueError:
        pass
    try:
        # Try year-month (YYYY-MM) -> first day of month
        return datetime.strptime(s, "%Y-%m").date()
    except ValueError:
        pass
    try:
        # Try month name year (e.g. March 2026)
        return datetime.strptime(s, "%B %Y").date()
    except ValueError:
        pass
    try:
        # Try abbreviated month name year (e.g. Mar 2026)
        return datetime.strptime(s, "%b %Y").date()
    except ValueError:
        pass
    # Last resort: extract year and month from any string
    import re
    m = re.search(r'(\d{4})[-/](\d{1,2})', s)
    if m:
        return date(int(m.group(1)), int(m.group(2)), 1)
    return None


def _parse_date(s: Optional[str]) -> Optional[str]:
    """Store date as string — SQLAlchemy Date column accepts string coercion."""
    if not s:
        return None
    return s


def _coerce_field_value(complaint: Any, field: str, new_val: str) -> Any:
    """Coerce string correction values into the right type for the complaint model."""
    if field in ("manufacturing_date", "expiry_date"):
        return new_val
    if field in ("created_by_user_id", "assigned_to_user_id"):
        return uuid.UUID(new_val)
    return new_val


def _to_list_out(c: Any) -> ComplaintOut:
    return ComplaintOut(
        complaint_id=str(c.complaint_id),
        complaint_number=c.complaint_number,
        product_name=c.product_name,
        batch_lot_number=c.batch_lot_number,
        defect_summary=c.defect_summary,
        issue_category=c.issue_category,
        workflow_status=c.workflow_status,
        created_at=c.created_at.isoformat() if c.created_at else None,
    )


def _to_detail(c: Any) -> ComplaintDetail:
    def to_iso(d: Any) -> Optional[str]:
        if isinstance(d, (date, datetime)):
            return d.isoformat()
        return d

    return ComplaintDetail(
        complaint_id=str(c.complaint_id),
        complaint_number=c.complaint_number,
        raw_input_text=c.raw_input_text,
        complaint_source=c.complaint_source,
        customer_name=c.customer_name,
        product_name=c.product_name,
        product_strength_grade=c.product_strength_grade,
        batch_lot_number=c.batch_lot_number,
        manufacturing_date=to_iso(c.manufacturing_date),
        expiry_date=to_iso(c.expiry_date),
        affected_quantity=c.affected_quantity,
        issue_category=c.issue_category,
        defect_summary=c.defect_summary,
        severity_level=c.severity_level,
        priority_level=c.priority_level,
        workflow_status=c.workflow_status,
        ai_summary=c.ai_summary,
        capa_recommendations=c.capa_recommendations,
        root_cause_analysis=c.root_cause_analysis,
        duplicate_info=c.duplicate_info,
        created_at=c.created_at.isoformat() if c.created_at else None,
        committed_at=c.committed_at.isoformat() if c.committed_at else None,
    )


def _compute_risk(llm: LLMService, fields: dict[str, Any]) -> dict[str, Any]:
    """Dedicated risk computation helper (used by /risk and workflow)."""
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
    return {
        "ai_risk_level": level,
        "rationale": f"{level}-risk product quality complaint.",
        "escalation_required": level in ("High", "Medium"),
        "risk_factors": factors,
        "_confidence": 0.86,
    }


def _compute_summary(llm: LLMService, fields: dict[str, Any], risk_level: str) -> dict[str, Any]:
    """Dedicated summary computation helper (used by /summary and workflow)."""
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
        "key_facts": {"product": product, "batch": batch, "issue": defect, "risk": risk_level},
        "_confidence": 0.9,
    }
