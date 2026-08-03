"""
Shared FastAPI dependencies (DB session, current user stub, settings).

NOTE: Full authentication (JWT/OAuth) is out of scope for this assignment build.
A lightweight "current user" stub is provided so audit logs always have an actor,
matching the audit trail requirements in 05_Database/PostgreSQL_Schema_Design.md.
Swap `get_current_user` with real auth middleware in production.
"""
from typing import Generator

from fastapi import Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.config import Settings, get_settings


def db_session(db: Session = Depends(get_db)) -> Session:
    return db


def current_settings(settings: Settings = Depends(get_settings)) -> Settings:
    return settings


class CurrentUser:
    """Stub representing the authenticated reviewer/QA user."""

    id = "00000000-0000-0000-0000-000000000001"
    username = "demo_qa_reviewer"
    full_name = "Demo QA Reviewer"
    role = "qa_investigator"


def get_current_user() -> CurrentUser:
    return CurrentUser()
