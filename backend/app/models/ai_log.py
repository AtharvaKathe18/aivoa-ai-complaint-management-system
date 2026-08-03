import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import String, Numeric, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class AILog(Base):
    """Per-agent AI execution trace. One row per LangGraph node execution,
    matching the audit/traceability requirement in 05_Database design docs."""

    __tablename__ = "ai_logs"

    ai_log_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    complaint_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("complaints.complaint_id"), nullable=False
    )
    attachment_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("complaint_attachments.attachment_id"), nullable=True
    )

    agent_name: Mapped[str] = mapped_column(String(100), nullable=False)
    model_provider: Mapped[str] = mapped_column(String(80), nullable=False, default="Groq")
    model_name: Mapped[str] = mapped_column(String(80), nullable=False, default="gemma2-9b-it")
    workflow_version: Mapped[str] = mapped_column(String(40), nullable=False, default="v1")
    prompt_version: Mapped[str] = mapped_column(String(40), nullable=False, default="v1")

    input_payload: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    output_payload: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    confidence_score: Mapped[Optional[float]] = mapped_column(Numeric(5, 4), nullable=True)
    token_usage: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)

    execution_status: Mapped[str] = mapped_column(String(30), nullable=False, default="success")
    error_details: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)

    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    complaint = relationship("Complaint", back_populates="ai_logs")
