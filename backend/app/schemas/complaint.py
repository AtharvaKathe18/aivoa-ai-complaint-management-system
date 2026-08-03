from typing import Any, Optional
from pydantic import BaseModel, Field


class ComplaintField(BaseModel):
    """A single structured complaint field extracted by AI."""

    name: str
    value: Any
    confidence: float = 0.0
    evidence: Optional[str] = None
    is_critical: bool = False


class ComplaintDraft(BaseModel):
    """Structured complaint fields produced by the extraction step."""

    complaint_id: str
    fields: list[ComplaintField] = []
    missing_fields: list[str] = []
    warnings: list[str] = []
    confidence: float = 0.0


class CorrectionIn(BaseModel):
    """Conversational correction applied by the user to the AI draft."""

    complaint_id: str
    message: str  # free-text correction instruction


class RiskOut(BaseModel):
    ai_risk_level: str
    rationale: str
    escalation_required: bool
    confidence: float
    risk_factors: list[str] = []


class SummaryOut(BaseModel):
    narrative: str
    key_facts: dict[str, Any]
    confidence: float


class CapaOut(BaseModel):
    containment: list[dict[str, str]] = []
    corrective: list[dict[str, str]] = []
    preventive: list[dict[str, str]] = []
    confidence: float
    justification: Optional[str] = None


class RootCauseOut(BaseModel):
    root_cause: str
    contributing_factors: list[str] = []
    confidence: float
    recommendation: Optional[str] = None


class DuplicateOut(BaseModel):
    has_likely_duplicate: bool
    top_candidates: list[dict[str, Any]] = []
    review_required: bool
    confidence: float


class SaveOut(BaseModel):
    status: str
    complaint_id: str
    complaint_number: str
    ai_run_id: str
    audit_event_count: int


class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str


class ChatResponse(BaseModel):
    complaint_id: str
    reply: str
    applied_corrections: list[dict[str, Any]] = []
    regenerate_required: list[str] = []


class UploadOut(BaseModel):
    complaint_id: str
    file_name: str
    file_size_bytes: int
    file_mime_type: str
    extracted_text: Optional[str] = None
    ocr_confidence: Optional[float] = None


# --- ORM-style output schemas ---

class ComplaintOut(BaseModel):
    complaint_id: str
    complaint_number: str
    product_name: Optional[str] = None
    batch_lot_number: Optional[str] = None
    defect_summary: Optional[str] = None
    issue_category: Optional[str] = None
    workflow_status: str
    created_at: Optional[str] = None


class ComplaintDetail(BaseModel):
    complaint_id: str
    complaint_number: str
    raw_input_text: Optional[str] = None
    complaint_source: Optional[str] = None
    customer_name: Optional[str] = None
    product_name: Optional[str] = None
    product_strength_grade: Optional[str] = None
    batch_lot_number: Optional[str] = None
    manufacturing_date: Optional[str] = None
    expiry_date: Optional[str] = None
    affected_quantity: Optional[str] = None
    issue_category: Optional[str] = None
    defect_summary: Optional[str] = None
    severity_level: Optional[str] = None
    priority_level: Optional[str] = None
    workflow_status: str
    ai_summary: Optional[str] = None
    capa_recommendations: Optional[dict] = None
    root_cause_analysis: Optional[dict] = None
    duplicate_info: Optional[dict] = None
    created_at: Optional[str] = None
    committed_at: Optional[str] = None

    class Config:
        from_attributes = True
