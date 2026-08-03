# 06 API

## Purpose
This folder defines FastAPI contract design for complaint intake, AI workflow execution, correction, and persistence.

## API Design Goals
| Goal | How It Is Addressed |
|---|---|
| Predictable contracts | Explicit request/response schemas per workflow stage |
| Orchestrated AI flow | Dedicated endpoints mapped to LangGraph stages |
| Traceability | Return run identifiers and metadata in responses |
| Safe corrections | Support patch-style updates with reason tracking |

## Document Map
- API_Catalog.md
- Request_Response_Contracts.md
- Security_and_Access_Control.md
- Complete_REST_API_Design.md
