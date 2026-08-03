import uuid
from datetime import datetime, date
from typing import Optional

from sqlalchemy import String, Text, Date, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship


from app.database import Base


class Complaint(Base):
    """Master complaint record. workflow_status tracks the AI/human review lifecycle:
    draft -> pending_triage -> under_review -> ready_to_commit -> saved
    """

    __tablename__ = "complaints"

    complaint_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    complaint_number: Mapped[str] = mapped_column(String(40), unique=True, nullable=False)

    complaint_source: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    customer_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    product_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    product_strength_grade: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    batch_lot_number: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    manufacturing_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    expiry_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    affected_quantity: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    issue_category: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    defect_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    severity_level: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    priority_level: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)

    # AI-produced artifacts stored inline for quick read access (in addition to ai_logs history)
    ai_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    capa_recommendations: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    root_cause_analysis: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    duplicate_info: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    raw_input_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


    workflow_status: Mapped[str] = mapped_column(String(40), nullable=False, default="draft")

    created_by_user_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.user_id"), nullable=True
    )
    assigned_to_user_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.user_id"), nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow
    )
    committed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    attachments = relationship("ComplaintAttachment", back_populates="complaint", cascade="all, delete-orphan")
    risk_assessments = relationship("RiskAssessment", back_populates="complaint", cascade="all, delete-orphan")
    ai_logs = relationship("AILog", back_populates="complaint", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="complaint", cascade="all, delete-orphan")
