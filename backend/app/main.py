"""
AIVOA — AI-Powered Customer Complaint Management System (QMS).

FastAPI application entry point.
"""
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import Base, engine
from app.routers.health import router as health_router
from app.routers.complaints import router as complaints_router

# Import models so SQLAlchemy registers them with Base metadata
from app.models import user, complaint, attachment, risk_assessment, ai_log, audit_log  # noqa: F401

settings = get_settings()
logging.basicConfig(level=settings.LOG_LEVEL)

app = FastAPI(
    title="AIVOA — Customer Complaint Management System",
    description=(
        "AI-powered pharmaceutical QMS complaint intake, extraction, risk assessment, "
        "summary, CAPA, root cause, and auditable PostgreSQL persistence."
    ),
    version="1.0.0",
)

# CORS — allow the React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(health_router)
app.include_router(complaints_router)


@app.on_event("startup")
def _startup() -> None:
    """Create all tables on startup (for development; use Alembic for production).

    Wrapped in a try/except so the API can still serve health-check and docs
    even if the database is temporarily unavailable.
    """
    try:
        Base.metadata.create_all(bind=engine)
    except Exception as exc:  # pragma: no cover - environment-dependent
        logging.warning("Could not create tables on startup: %s", exc)
