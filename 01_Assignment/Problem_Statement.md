# Problem Statement

## Context
The AIVOA assignment requires an AI-powered Customer Complaint Management System for the pharmaceutical manufacturing industry.

## Problem Definition
Complaint information can arrive as unstructured text or PDF documents. The system must transform this input into structured complaint records, support user corrections, perform AI-assisted analysis, and store the final complaint record.

## Required Problem Outcomes
| Outcome ID | Required Outcome |
|---|---|
| PO-01 | Accept complaint text and PDF uploads. |
| PO-02 | Extract structured complaint information using AI. |
| PO-03 | Auto-fill complaint form data from extraction. |
| PO-04 | Support conversational corrections before finalization. |
| PO-05 | Produce AI risk assessment, complaint summary, and CAPA recommendation. |
| PO-06 | Detect potential duplicate complaints. |
| PO-07 | Save final complaint data into PostgreSQL. |

## Technology Constraints
| Constraint | Required Technology |
|---|---|
| Frontend | React + Redux |
| Backend | FastAPI |
| AI workflow | LangGraph |
| LLM | Groq API (gemma2-9b-it) |
| Persistence | PostgreSQL |
| UI typography | Google Inter Font |
