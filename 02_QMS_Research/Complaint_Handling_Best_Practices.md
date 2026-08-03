# Complaint Handling Best Practices

## Standard Complaint Lifecycle
```mermaid
flowchart LR
  A[Intake] --> B[Triage]
  B --> C[Investigation]
  C --> D[Risk Decision]
  D --> E[CAPA Planning]
  E --> F[Closure and Monitoring]
```

## Best-Practice Controls by Stage
| Stage | Best Practice | Project Application |
|---|---|---|
| Intake | Capture complete source evidence | Accept text and PDF with linked source metadata |
| Triage | Prioritize based on product and potential harm | AI pre-risk plus human verification |
| Investigation | Use standardized fields for consistency | AI extraction to structured schema |
| Risk Decision | Require documented rationale | Risk rationale field is mandatory |
| CAPA | Align actions to root cause hypothesis | CAPA suggestions include category and urgency |
| Closure | Ensure complete documentation | Save final summary and approvals |

## Pharmaceutical Complaint Examples
| Complaint Type | Example Narrative | Expected Classification Consideration |
|---|---|---|
| Packaging integrity | "Blister seal broken in 3 strips from carton" | Potential contamination risk |
| Labeling issue | "Strength printed as 50 mg on outer box, inner label says 25 mg" | Mislabeling seriousness and distribution impact |
| Product appearance | "Tablets show black specks and unusual odor" | Possible quality defect, escalate quickly |
| Container leakage | "Syrup bottle cap leaked during normal storage" | Packaging failure with stability concern |

## AI-Specific Best Practices
1. Keep extraction schema stable and versioned.
2. Require reviewer confirmation for critical fields: product, batch, risk, and event description.
3. Use duplicate detection to identify recurring batch trends.
4. Display confidence and rationale, not just final labels.

## Common Failure Modes and Prevention
| Failure Mode | Prevention Control |
|---|---|
| AI misses batch number in scanned PDF | OCR quality check and manual confirmation step |
| Investigator overwrites fields without reason | Mandatory change reason for critical edits |
| CAPA suggestions too generic | Map CAPA library by complaint category and severity |
