# AIVOA Backend

FastAPI backend for the AI-Powered Customer Complaint Management System.

## Prerequisites
- Python 3.11+
- PostgreSQL 14+
- A Groq API key (optional — falls back to stub mode without one)

## Quick Start

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate
# macOS / Linux
# source .venv/bin/activate

pip install -r requirements.txt
```

### Database Setup

The backend requires a running PostgreSQL instance. See [DATABASE_SETUP_GUIDE.md](./DATABASE_SETUP_GUIDE.md) for complete commands to:
- Create the `aivoa` database
- Create/reset the `postgres` user
- Run Alembic migrations

Or run the quick setup below (Windows/macOS/Linux):

```bash
# 1. Create database (run as PostgreSQL superuser)
psql -U postgres -c "CREATE DATABASE aivoa;"

# 2. Set/reset the postgres user password
psql -U postgres -c "ALTER USER postgres WITH PASSWORD 'postgres';"

# 3. Run migrations
alembic upgrade head

# 4. Start the server
uvicorn app.main:app --reload --port 8000
```

### Configure environment

```bash
cp .env.example .env
# Edit .env if your PostgreSQL credentials differ from the defaults
```

**Default credentials** (adjust in `.env` if yours differ):
- **Username:** `postgres`
- **Password:** `postgres`
- **Host:** `localhost`
- **Port:** `5432`
- **Database:** `aivoa`

The `DATABASE_URL` format is:
```
postgresql+psycopg2://<USERNAME>:<PASSWORD>@<HOST>:<PORT>/<DATABASE>
```

API docs are available at http://localhost:8000/docs

## Project Structure

```
backend/
├── app/
│   ├── main.py          # FastAPI app — CORS, routers, startup
│   ├── config.py        # Settings (pydantic-settings, .env loader)
│   ├── database.py      # SQLAlchemy engine/session/Base
│   ├── dependencies.py  # FastAPI dependencies (DB, current user stub)
│   ├── models/          # SQLAlchemy ORM models
│   │   ├── user.py
│   │   ├── complaint.py
│   │   ├── attachment.py
│   │   ├── risk_assessment.py
│   │   ├── ai_log.py
│   │   └── audit_log.py
│   ├── schemas/         # Pydantic response/request models
│   ├── repositories/    # Data-access layer
│   ├── services/        # Business logic (LLM, LangGraph workflow)
│   │   ├── llm_service.py
│   │   └── workflow.py
│   └── routers/         # FastAPI route handlers
│       ├── health.py
│       └── complaints.py
├── alembic/             # Database migrations
└── .env.example
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/complaints/text` | Create complaint from text |
| POST | `/api/complaints/upload` | Upload a complaint file (PDF/text) |
| POST | `/api/complaints/{id}/extract` | Run the full AI extraction workflow |
| POST | `/api/complaints/{id}/corrections` | Apply field corrections |
| POST | `/api/complaints/{id}/chat` | AI Copilot conversation |
| POST | `/api/complaints/{id}/risk` | Generate risk assessment |
| POST | `/api/complaints/{id}/summary` | Generate summary |
| POST | `/api/complaints/{id}/capa` | Generate CAPA recommendations |
| POST | `/api/complaints/{id}/root-cause` | Generate root cause analysis |
| POST | `/api/complaints/{id}/save` | Finalize and commit to DB |
| GET  | `/api/complaints` | List complaints |
| GET  | `/api/complaints/{id}` | Get complaint detail |
| GET  | `/api/complaints/{id}/history` | Audit + AI trace |
| GET  | `/api/complaints/{id}/duplicates` | Find duplicate candidates |

## Architecture Notes

- **LangGraph workflow**: 10-agent pipeline with deterministic stub fallback when LangGraph
  is not installed or Groq key is absent.
- **Human-in-the-loop**: AI outputs are not auto-finalized; `/save` requires the reviewer
  to confirm before persistence (per QMS compliance requirements).
- **Audit trail**: Every complaint action and AI execution is logged to `audit_logs` and
  `ai_logs` tables for traceability.
- **OCR**: PDF text extraction uses `pypdf` as a placeholder. Production OCR (Tesseract /
  Google Vision) should be integrated at the upload endpoint.
