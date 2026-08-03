# Feature Checklist

## Core Features
| Feature | Required | Status |
|---|---|---|
| Complaint text input | Yes | Documented |
| Complaint PDF upload | Yes | Documented |
| AI structured extraction | Yes | Documented |
| Auto-fill complaint form | Yes | Documented |
| Conversational correction | Yes | Documented |
| AI risk assessment | Yes | Documented |
| Complaint summary generation | Yes | Documented |
| CAPA recommendation | Yes | Documented |
| Duplicate complaint detection | Yes | Documented |
| Save complaint to PostgreSQL | Yes | Documented |

## End-to-End Coverage Check
```mermaid
flowchart TD
  A[Input Text or PDF] --> B[AI Extraction]
  B --> C[Auto-Fill]
  C --> D[Conversational Correction]
  D --> E[Risk Assessment]
  E --> F[Summary]
  F --> G[CAPA]
  G --> H[Duplicate Detection]
  H --> I[Save to PostgreSQL]
```
