# 05 Database

## Purpose
This folder specifies PostgreSQL data design for complaints, AI artifacts, CAPA suggestions, duplicate links, and audit traceability.

## Data Design Priorities
| Priority | Application |
|---|---|
| Traceability | Keep immutable history of AI outputs and user corrections |
| Consistency | Structured complaint schema for reliable querying |
| Reviewability | Preserve risk and CAPA decision history |
| Extensibility | Support additional complaint categories and rules later |

## Document Map
- Domain_Model_and_Entities.md
- Data_Dictionary_Template.md
- Retention_and_Audit_Requirements.md
- PostgreSQL_Schema_Design.md
