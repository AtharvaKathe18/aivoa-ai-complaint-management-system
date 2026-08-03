# Human in the Loop and Risk Controls

## Human Review Policy
AI recommendations are advisory. Final complaint classification, risk level, and CAPA decisions require human confirmation.

## Review Control Points
| Control Point | Trigger | Reviewer Action |
|---|---|---|
| Extraction review | AI auto-fill completed | Confirm/edit required fields |
| Risk review | AI risk generated | Validate risk class and rationale |
| CAPA review | CAPA list generated | Select and refine practical actions |
| Duplicate review | Similar records found | Confirm duplicate linkage or mark unique |
| Final save | User submits complaint | Ensure completeness and approval conditions |

## Escalation Rules
| Condition | Required Response |
|---|---|
| Potential patient harm indicators | Force QA manager review before closure |
| Sterility/contamination signal | Mark as urgent and trigger escalation flag |
| Missing critical fields | Block final save until corrected |

## Risk Control Flow
```mermaid
flowchart TD
  A[AI Output Produced] --> B{Critical Field or High Risk?}
  B -- Yes --> C[Mandatory Human Validation]
  C --> D{Approved?}
  D -- No --> E[Correction + Regenerate]
  E --> C
  D -- Yes --> F[Proceed to Next Stage]
  B -- No --> F
```

## Audit Requirements for Human-in-Loop
- Reviewer identity.
- Timestamp of decision.
- Original AI value.
- Final approved value.
- Change reason for critical edits.

## Practical Example
AI sets risk to Medium for blister damage. Reviewer sees note in complaint PDF mentioning powder residue and updates risk to High with reason "possible seal breach contamination risk". System stores both versions and reviewer rationale.
