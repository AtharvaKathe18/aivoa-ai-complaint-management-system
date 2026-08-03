# AIVOA — AI-Powered Customer Complaint Management System

A full-stack pharmaceutical Quality Management System (QMS) complaint management platform featuring a 10-agent LangGraph AI workflow for automated complaint extraction, risk classification, duplicate detection, CAPA, and root cause analysis — with an auditable PostgreSQL backend and a React/TypeScript frontend.

## Project Structure

```
AIVOA-Assignment/
├── 01_Assignment/              # Project overview, requirements, success criteria
├── 02_QMS_Research/            # Pharmaceutical QMS research & regulatory framework
├── 03_UI_References/           # Personas, user journeys, wireframes, screenshots
├── 04_AI_Workflow/             # 10-agent LangGraph design & prompt strategy
├── 05_Database/                # PostgreSQL schema & domain model
├── 06_API/                     # REST API design & contracts
├── 07_Demo_Data/               # Synthetic complaint data & demo scenarios
├── 08_Project_Plan/            # WBS, milestones, risks
│   └── Software_Development_Roadmap.md  # ← Detailed development roadmap
├── backend/                    # FastAPI application
│   ├── app/
│   │   ├── main.py            # FastAPI app, CORS, routers
│   │   ├── config.py          # Settings (.env loader)
│   │   ├── database.py        # SQLAlchemy engine & session
│   │   ├── models/            # ORM models (6 tables)
│   │   ├── schemas/           # Pydantic schemas
│   │   ├── repositories/      # Data-access layer
│   │   ├── services/          # LLM service + LangGraph workflow
│   │   └── routers/           # health + complaints routes
│   ├── alembic/                # Database migrations
│   ├── requirements.txt
│   └── .env.example
├── frontend/                   # React + Vite + TypeScript
│   ├── src/
│   │   ├── api/               # Axios client & typed API layer
│   │   ├── components/        # Reusable UI (form, copilot, cards, upload)
│   │   ├── hooks/             # Custom React hooks
│   │   ├── pages/             # Route pages (Dashboard, Complaint, History, Settings)
│   │   ├── store/             # Redux Toolkit state management
│   │   ├── types/             # TypeScript types mirroring backend schemas
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   └── ... (vite, tailwind, tsconfig)
├── docs/                       # Cross-referenced documentation index
├── sample_data/                # Sample complaint files for testing
└── README.md                   # This file
```

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 20+
- PostgreSQL 14+
- Docker (optional, for PostgreSQL)

### 1. Backend Setup

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate
# macOS / Linux
# source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
# Edit .env — set DATABASE_URL and optionally GROQ_API_KEY

# Start PostgreSQL (with Docker)
docker run -d --name aivoa-pg -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=aivoa \
  -p 5432:5432 postgres:15

# Create tables
alembic upgrade head

# Run backend
uvicorn app.main:app --reload --port 8000
```

### 2. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173) — the API is proxied to `http://localhost:8000`.

### 3. Demo Without External APIs

The system runs fully offline without a Groq API key. All AI agents fall back to deterministic
stub responses, enabling end-to-end testing. To enable AI, set `GROQ_API_KEY` in `backend/.env`.

## Key Features

- **10-Agent AI Workflow** (LangGraph): User Input → PDF Processing → Extraction → Validation → Risk → Summary → Duplicates → CAPA → Root Cause → Corrections
- **AI Copilot**: Conversational interface for reviewing and correcting AI-generated fields
- **Risk Assessment**: High/Medium/Low classification with escalation flags
- **Duplicate Detection**: Batch + semantic similarity matching
- **CAPA Recommendations**: Containment, corrective, and preventive actions
- **Audit Trail**: Every action logged per 21 CFR Part 11 and GDPR
- **Human-in-the-Loop**: AI insights are recommendations; `/save` requires explicit reviewer confirmation
- **PostgreSQL Persistence**: Full schema with indexes, foreign keys, and audit tables

## API Documentation

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Documentation

| Document | Description |
|----------|-------------|
| [Development Roadmap](08_Project_Plan/Software_Development_Roadmap.md) | Phased roadmap with milestones, deliverables, dependencies, testing, and completion criteria |
| [Backend README](backend/README.md) | Backend setup, API reference, architecture notes |
| [Frontend README](frontend/README.md) | Frontend development guide and component reference |
| [Docs Index](docs/README.md) | Cross-referenced index of all design and research documents |
| [Sample Data](sample_data/README.md) | Sample complaint files for testing |

## License

This project is part of the AIVOA assignment for pharmaceutical QMS development.
