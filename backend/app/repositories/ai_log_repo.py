"""
Data-access layer for AI execution trace logs.

Each row in the ``ai_logs`` table corresponds to one LangGraph node
execution, providing the auditable trace required by 05_Database design
docs and the AI trace view on the Complaint History page.
"""
import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.ai_log import AILog


class AILogRepository:
    """Data-access layer for the AI execution trace (ai_logs table)."""

    def __init__(self, db: Session):
        self.db = db

    def log_execution(
        self,
        complaint_id: uuid.UUID,
        agent_name: str,
        input_payload: Optional[dict] = None,
        output_payload: Optional[dict] = None,
        confidence_score: Optional[float] = None,
        execution_status: str = "success",
        error_details: Optional[dict] = None,
        model_provider: str = "Groq",
        model_name: str = "gemma2-9b-it",
        token_usage: Optional[dict] = None,
        attachment_id: Optional[uuid.UUID] = None,
        workflow_version: str = "v1",
        prompt_version: str = "v1",
    ) -> AILog:
        """Persist a single agent/node execution record."""
        log = AILog(
            complaint_id=complaint_id,
            attachment_id=attachment_id,
            agent_name=agent_name,
            model_provider=model_provider,
            model_name=model_name,
            workflow_version=workflow_version,
            prompt_version=prompt_version,
            input_payload=input_payload,
            output_payload=output_payload,
            confidence_score=confidence_score,
            token_usage=token_usage,
            execution_status=execution_status,
            error_details=error_details,
            completed_at=datetime.utcnow() if execution_status != "running" else None,
        )
        self.db.add(log)
        self.db.commit()
        self.db.refresh(log)
        return log

    def get_by_complaint(
        self, complaint_id: uuid.UUID, skip: int = 0, limit: int = 200
    ) -> list[AILog]:
        """Return all AI log entries for a given complaint, newest first."""
        stmt = (
            select(AILog)
            .where(AILog.complaint_id == complaint_id)
            .order_by(AILog.started_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return self.db.execute(stmt).scalars().all()
