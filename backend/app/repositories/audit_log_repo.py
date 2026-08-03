import uuid
from typing import Optional
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog


class AuditLogRepository:
    """Data-access layer for the immutable audit trail."""

    def __init__(self, db: Session):
        self.db = db

    def log_event(
        self,
        action_type: str,
        entity_type: str,
        entity_id: Optional[uuid.UUID] = None,
        complaint_id: Optional[uuid.UUID] = None,
        actor_user_id: Optional[uuid.UUID] = None,
        actor_type: str = "user",
        previous_value: Optional[dict] = None,
        new_value: Optional[dict] = None,
        change_reason: Optional[str] = None,
        request_id: Optional[str] = None,
    ) -> AuditLog:
        log = AuditLog(
            complaint_id=complaint_id,
            actor_user_id=actor_user_id,
            actor_type=actor_type,
            action_type=action_type,
            entity_type=entity_type,
            entity_id=entity_id,
            previous_value=previous_value,
            new_value=new_value,
            change_reason=change_reason,
            request_id=request_id,
            created_at=datetime.utcnow(),
        )
        self.db.add(log)
        self.db.commit()
        self.db.refresh(log)
        return log

    def get_for_complaint(self, complaint_id: uuid.UUID, skip: int = 0, limit: int = 200) -> list[AuditLog]:
        stmt = (
            select(AuditLog)
            .where(AuditLog.complaint_id == complaint_id)
            .order_by(AuditLog.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return self.db.execute(stmt).scalars().all()
