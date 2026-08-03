# Project Overview

## Assignment Context
Build an AI-powered Customer Complaint Management System for the pharmaceutical manufacturing industry.

## Goal
Enable faster, structured, and reviewable complaint handling from intake to final database save.

## Mandatory Technology Stack
| Layer | Technology |
|---|---|
| Frontend | React |
| State Management | Redux |
| Backend API | FastAPI |
| AI Orchestration | LangGraph |
| LLM | Groq API (gemma2-9b-it) |
| Database | PostgreSQL |
| UI Font | Google Inter Font |

## Required Application Capabilities
1. Accept complaint text or PDF upload.
2. Extract structured complaint information using AI.
3. Auto-fill the complaint form.
4. Allow conversational corrections.
5. Perform AI Risk Assessment.
6. Generate Complaint Summary.
7. Recommend CAPA.
8. Detect duplicate complaints.
9. Save the complaint into the database.

## High-Level Workflow
```mermaid
flowchart LR
  A[Complaint Text or PDF] --> B[AI Extraction]
  B --> C[Auto-Filled Complaint Form]
  C --> D[Conversational Corrections]
  D --> E[AI Risk Assessment]
  E --> F[Complaint Summary]
  F --> G[CAPA Recommendation]
  G --> H[Duplicate Detection]
  H --> I[Save to PostgreSQL]
```

## Scope Boundary
This document set is limited to the AIVOA assignment capabilities and mandatory stack.
