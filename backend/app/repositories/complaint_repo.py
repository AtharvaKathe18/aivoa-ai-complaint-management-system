import uuid
from datetime import date
from typing import Any, Optional

from sqlalchemy import select, func, or_
from sqlalchemy.orm import Session

from app.models.complaint import Complaint
from app.models.attachment import ComplaintAttachment
from app.models.risk_assessment import RiskAssessment
from app.models.user import User


class ComplaintRepository:
    """Data-access layer for complaints and their child entities."""

    def __init__(self, db: Session):
        self.db = db

    # ---- Complaint CRUD ----

    def create_complaint(self, complaint_number: str, **kwargs: Any) -> Complaint:
        complaint = Complaint(complaint_number=complaint_number, **kwargs)
        self.db.add(complaint)
        self.db.commit()
        self.db.refresh(complaint)
        return complaint

    def get_by_id(self, complaint_id: uuid.UUID) -> Optional[Complaint]:
        return self.db.get(Complaint, complaint_id)

    def get_by_number(self, complaint_number: str) -> Optional[Complaint]:
        stmt = select(Complaint).where(Complaint.complaint_number == complaint_number)
        return self.db.execute(stmt).scalar_one_or_none()

    def list_complaints(
        self,
        skip: int = 0,
        limit: int = 50,
        status: Optional[str] = None,
    ) -> list[Complaint]:
        stmt = select(Complaint).order_by(Complaint.created_at.desc())
        if status:
            stmt = stmt.where(Complaint.workflow_status == status)
        stmt = stmt.offset(skip).limit(limit)
        return self.db.execute(stmt).scalars().all()

    def update_complaint(
        self, complaint: Complaint, updates: dict[str, Any], actor: Optional[uuid.UUID] = None
    ) -> Complaint:
        for key, value in updates.items():
            if hasattr(complaint, key) and key not in {"complaint_id", "complaint_number", "created_at"}:
                setattr(complaint, key, value)
        self.db.add(complaint)
        self.db.commit()
        self.db.refresh(complaint)
        return complaint

    def set_workflow_status(self, complaint: Complaint, status: str) -> None:
        complaint.workflow_status = status
        self.db.add(complaint)
        self.db.commit()
        self.db.refresh(complaint)

    def set_committed(self, complaint: Complaint) -> None:
        from datetime import datetime
        complaint.workflow_status = "saved"
        complaint.committed_at = datetime.utcnow()
        self.db.add(complaint)
        self.db.commit()
        self.db.refresh(complaint)

    # ---- AI artifacts ----

    def save_ai_summary(self, complaint: Complaint, summary: str) -> None:
        complaint.ai_summary = summary
        self.db.add(complaint)
        self.db.commit()
        self.db.refresh(complaint)

    def save_capa(self, complaint: Complaint, capa: dict) -> None:
        complaint.capa_recommendations = capa
        self.db.add(complaint)
        self.db.commit()
        self.db.refresh(complaint)

    def save_root_cause(self, complaint: Complaint, root_cause: dict) -> None:
        complaint.root_cause_analysis = root_cause
        self.db.add(complaint)
        self.db.commit()
        self.db.refresh(complaint)

    def save_duplicate_info(self, complaint: Complaint, dup_info: dict) -> None:
        complaint.duplicate_info = dup_info
        self.db.add(complaint)
        self.db.commit()
        self.db.refresh(complaint)

    # ---- Attachments ----

    def save_attachment(self, complaint_id: uuid.UUID, file_name: str, mime_type: str,
                        size: int, storage_uri: str, checksum: Optional[str] = None,
                        uploaded_by: Optional[uuid.UUID] = None) -> ComplaintAttachment:
        attachment = ComplaintAttachment(
            complaint_id=complaint_id,
            file_name=file_name,
            file_mime_type=mime_type,
            file_size_bytes=size,
            storage_uri=storage_uri,
            checksum_sha256=checksum,
            uploaded_by_user_id=uploaded_by,
        )
        self.db.add(attachment)
        self.db.commit()
        self.db.refresh(attachment)
        return attachment

    # ---- Risk assessment ----

    def save_risk_assessment(
        self, complaint_id: uuid.UUID, risk_level: str, rationale: str,
        escalation_required: bool, confidence: float, risk_factors: list[str]
    ) -> RiskAssessment:
        risk = RiskAssessment(
            complaint_id=complaint_id,
            ai_risk_level=risk_level,
            rationale=rationale,
            escalation_required=escalation_required,
        )
        self.db.add(risk)
        self.db.commit()
        self.db.refresh(risk)
        return risk

    # ---- Duplicate detection query ----

    def find_duplicates(
        self, product_name: Optional[str], batch_lot_number: Optional[str],
        defect_summary: Optional[str], limit: int = 10, exclude_id: Optional[uuid.UUID] = None
    ) -> list[tuple[Complaint, float]]:
        """Find similar complaints for duplicate detection.

        Uses a simple similarity heuristic combining product, batch, and issue category.
        Returns (complaint, similarity_score) sorted by descending similarity.
        """
        stmt = select(Complaint)
        if exclude_id:
            stmt = stmt.where(Complaint.complaint_id != exclude_id)

        filters = []
        if product_name:
            filters.append(Complaint.product_name == product_name)
        if batch_lot_number:
            filters.append(Complaint.batch_lot_number == batch_lot_number)
        if defect_summary:
            tokens = defect_summary.lower().split()
            if tokens:
                ilike_filters = [
                    func.lower(Complaint.defect_summary).like(f"%{t}%") for t in tokens[:4]
                ]
                filters.append(or_(*ilike_filters))

        if filters:
            stmt = stmt.where(or_(*filters))
        stmt = stmt.limit(limit * 2)
        complaints = self.db.execute(stmt).scalars().all()

        scored: list[tuple[Complaint, float]] = []
        for c in complaints:
            score = self._similarity_score(
                (product_name, batch_lot_number, defect_summary),
                (c.product_name, c.batch_lot_number, c.defect_summary),
            )
            if score > 0:
                scored.append((c, min(score, 1.0)))

        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:limit]

    def _similarity_score(
        self,
        a: tuple[Optional[str], Optional[str], Optional[str]],
        b: tuple[Optional[str], Optional[str], Optional[str]],
    ) -> float:
        """Jaccard-style similarity on overlapping non-None tokens."""
        def tokens(s: Optional[str]) -> set[str]:
            if not s:
                return set()
            return set(w.strip(".,;:-_() ") for w in s.lower().split() if w.strip())

        sets = [tokens(a[i]) if a[i] else set() for i in range(3)]
        others = [tokens(b[i]) if b[i] else set() for i in range(3)]

        scores = []
        for s, o in zip(sets, others):
            if not s or not o:
                continue
            inter = s & o
            union = s | o
            if union:
                scores.append(len(inter) / len(union))
        return sum(scores) / len(scores) if scores else 0.0

    def next_complaint_number(self, year: int = date.today().year) -> str:
        """Generate the next sequential complaint number, e.g. CMP-2026-0001."""
        prefix = f"CMP-{year}-"
        stmt = select(Complaint).where(Complaint.complaint_number.like(prefix + "%"))
        existing = self.db.execute(stmt).scalars().all()
        max_seq = 0
        for c in existing:
            try:
                seq = int(c.complaint_number.split("-")[-1])
                max_seq = max(max_seq, seq)
            except (ValueError, IndexError):
                continue
        return f"{prefix}{max_seq + 1:04d}"

    def get_or_create_user(self, username: str, full_name: str, email: str, role: str = "qa_investigator") -> User:
        from sqlalchemy import select as sql_select
        stmt = sql_select(User).where(User.username == username)
        user = self.db.execute(stmt).scalar_one_or_none()
        if user:
            return user
        user = User(username=username, full_name=full_name, email=email, role=role)
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user
