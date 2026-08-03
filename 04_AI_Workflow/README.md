# 04 AI Workflow

## Purpose
This folder defines how LangGraph orchestrates AI tasks using Groq gemma2-9b-it for complaint extraction, correction, risk scoring, summarization, CAPA recommendation, and duplicate detection.

## AI Workflow Objectives
| Objective | Outcome |
|---|---|
| Structured extraction from text/PDF | Standardized complaint fields for downstream review |
| Human-in-loop corrections | Safe and auditable use of AI recommendations |
| Risk and CAPA guidance | Faster and more consistent QA decisions |
| Duplicate detection | Early visibility of repeat quality issues |

## Workflow Boundaries
- AI supports decision-making, but humans approve final complaint data.
- Outputs include rationale and confidence where available.
- Every stage records metadata for audit and troubleshooting.

## Document Map
- AI_Use_Cases.md
- Model_and_Prompt_Strategy.md
- Human_in_the_Loop_and_Risk_Controls.md
- Complete_AI_Agent_Workflow_Design.md
