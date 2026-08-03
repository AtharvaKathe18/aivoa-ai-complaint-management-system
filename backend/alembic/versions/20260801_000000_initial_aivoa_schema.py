"""Initial AIVOA schema — auto-generated migration.

Creates: users, complaints, complaint_attachments, risk_assessments,
ai_logs, audit_logs.
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers
revision = "20260801_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # users
    op.create_table(
        "users",
        sa.Column("user_id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("username", sa.String(120), nullable=False, unique=True),
        sa.Column("full_name", sa.String(180), nullable=False),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("role", sa.String(60), nullable=False, server_default="qa_investigator"),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default="true"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )

    # complaints
    op.create_table(
        "complaints",
        sa.Column("complaint_id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("complaint_number", sa.String(40), nullable=False, unique=True),
        sa.Column("complaint_source", sa.String(80), nullable=True),
        sa.Column("customer_name", sa.String(255), nullable=True),
        sa.Column("product_name", sa.String(255), nullable=True),
        sa.Column("product_strength_grade", sa.String(100), nullable=True),
        sa.Column("batch_lot_number", sa.String(100), nullable=True),
        sa.Column("manufacturing_date", sa.Date, nullable=True),
        sa.Column("expiry_date", sa.Date, nullable=True),
        sa.Column("affected_quantity", sa.String(120), nullable=True),
        sa.Column("issue_category", sa.String(120), nullable=True),
        sa.Column("defect_summary", sa.Text, nullable=True),
        sa.Column("severity_level", sa.String(20), nullable=True),
        sa.Column("priority_level", sa.String(20), nullable=True),
        sa.Column("ai_summary", sa.Text, nullable=True),
        sa.Column("capa_recommendations", postgresql.JSONB, nullable=True),
        sa.Column("root_cause_analysis", postgresql.JSONB, nullable=True),
        sa.Column("duplicate_info", postgresql.JSONB, nullable=True),
        sa.Column("raw_input_text", sa.Text, nullable=True),
        sa.Column("workflow_status", sa.String(40), nullable=False, server_default="draft"),
        sa.Column("created_by_user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.user_id"), nullable=True),
        sa.Column("assigned_to_user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.user_id"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("committed_at", sa.DateTime(timezone=True), nullable=True),
    )

    # complaint_attachments
    op.create_table(
        "complaint_attachments",
        sa.Column("attachment_id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("complaint_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("complaints.complaint_id"), nullable=False),
        sa.Column("uploaded_by_user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.user_id"), nullable=True),
        sa.Column("file_name", sa.String(255), nullable=False),
        sa.Column("file_mime_type", sa.String(120), nullable=False),
        sa.Column("file_size_bytes", sa.BigInteger, nullable=False),
        sa.Column("storage_uri", sa.Text, nullable=False),
        sa.Column("checksum_sha256", sa.String(64), nullable=True),
        sa.Column("attachment_status", sa.String(30), nullable=False, server_default="uploaded"),
        sa.Column("extracted_text", sa.Text, nullable=True),
        sa.Column("uploaded_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("processed_at", sa.DateTime(timezone=True), nullable=True),
    )

    # risk_assessments
    op.create_table(
        "risk_assessments",
        sa.Column("risk_assessment_id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("complaint_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("complaints.complaint_id"), nullable=False),
        sa.Column("ai_risk_level", sa.String(20), nullable=False),
        sa.Column("final_risk_level", sa.String(20), nullable=True),
        sa.Column("rationale", sa.Text, nullable=False),
        sa.Column("escalation_required", sa.Boolean, nullable=False, server_default="false"),
        sa.Column("assessed_by_user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.user_id"), nullable=True),
        sa.Column("assessment_status", sa.String(30), nullable=False, server_default="ai_generated"),
        sa.Column("assessed_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("approved_at", sa.DateTime(timezone=True), nullable=True),
    )

    # ai_logs
    op.create_table(
        "ai_logs",
        sa.Column("ai_log_id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("complaint_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("complaints.complaint_id"), nullable=False),
        sa.Column("attachment_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("complaint_attachments.attachment_id"), nullable=True),
        sa.Column("agent_name", sa.String(100), nullable=False),
        sa.Column("model_provider", sa.String(80), nullable=False, server_default="Groq"),
        sa.Column("model_name", sa.String(80), nullable=False, server_default="gemma2-9b-it"),
        sa.Column("workflow_version", sa.String(40), nullable=False, server_default="v1"),
        sa.Column("prompt_version", sa.String(40), nullable=False, server_default="v1"),
        sa.Column("input_payload", postgresql.JSONB, nullable=True),
        sa.Column("output_payload", postgresql.JSONB, nullable=True),
        sa.Column("confidence_score", sa.Numeric(5, 4), nullable=True),
        sa.Column("token_usage", postgresql.JSONB, nullable=True),
        sa.Column("execution_status", sa.String(30), nullable=False, server_default="success"),
        sa.Column("error_details", postgresql.JSONB, nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
    )

    # audit_logs
    op.create_table(
        "audit_logs",
        sa.Column("audit_log_id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("complaint_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("complaints.complaint_id"), nullable=True),
        sa.Column("actor_user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.user_id"), nullable=True),
        sa.Column("actor_type", sa.String(20), nullable=False, server_default="user"),
        sa.Column("action_type", sa.String(60), nullable=False),
        sa.Column("entity_type", sa.String(60), nullable=False),
        sa.Column("entity_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("previous_value", postgresql.JSONB, nullable=True),
        sa.Column("new_value", postgresql.JSONB, nullable=True),
        sa.Column("change_reason", sa.Text, nullable=True),
        sa.Column("request_id", sa.String(80), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )

    # Indexes
    op.create_index("idx_complaints_status", "complaints", ["workflow_status", "updated_at"])
    op.create_index("idx_complaints_batch", "complaints", ["batch_lot_number"])
    op.create_index("idx_ai_logs_agent", "ai_logs", ["agent_name", "execution_status", "started_at"])
    op.create_index("idx_audit_complaint", "audit_logs", ["complaint_id", "created_at"])
    op.create_index("idx_ai_logs_complaint", "ai_logs", ["complaint_id", "started_at"])


def downgrade() -> None:
    op.drop_index("idx_ai_logs_complaint", table_name="ai_logs")
    op.drop_index("idx_audit_complaint", table_name="audit_logs")
    op.drop_index("idx_ai_logs_agent", table_name="ai_logs")
    op.drop_index("idx_complaints_batch", table_name="complaints")
    op.drop_index("idx_complaints_status", table_name="complaints")
    op.drop_table("audit_logs")
    op.drop_table("ai_logs")
    op.drop_table("risk_assessments")
    op.drop_table("complaint_attachments")
    op.drop_table("complaints")
    op.drop_table("users")
