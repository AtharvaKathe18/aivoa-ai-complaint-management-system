# API Catalog

## Service Boundaries
```mermaid
flowchart LR
  UI[React + Redux Client] --> API[FastAPI Service]
  API --> WF[LangGraph Orchestrator]
  WF --> LLM[Groq gemma2-9b-it]
  API --> DB[(PostgreSQL)]
```

## Endpoint Inventory
| Endpoint | Method | Purpose | Notes |
|---|---|---|---|
| /api/complaints/draft | POST | Create complaint draft from text/PDF metadata | Starts intake workflow |
| /api/complaints/{id}/extract | POST | Run extraction stage | Returns structured fields and run ID |
| /api/complaints/{id}/corrections | POST | Apply conversational correction | Updates draft and history |
| /api/complaints/{id}/risk-assessment | POST | Generate AI risk output | Includes rationale |
| /api/complaints/{id}/summary | POST | Generate complaint summary | Uses latest approved draft |
| /api/complaints/{id}/capa | POST | Generate CAPA recommendations | Returns categorized actions |
| /api/complaints/{id}/duplicates | GET | Retrieve duplicate candidates | Returns ranked matches |
| /api/complaints/{id}/finalize | POST | Save final reviewed complaint | Persists master + audit entries |
| /api/complaints/{id} | GET | Retrieve complaint detail view | Includes AI and audit sections |

## Versioning Strategy
- Prefix APIs with /api.
- Contract changes are additive where possible.
- Breaking changes require version bump and migration note.

## Error Classification
| Class | Example |
|---|---|
| Validation error | Missing required product/batch fields before finalize |
| Workflow error | AI stage did not complete successfully |
| Authorization error | Reviewer lacks permission for risk approval |
| Data conflict | Attempt to finalize stale draft version |
