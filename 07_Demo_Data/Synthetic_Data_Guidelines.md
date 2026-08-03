# Synthetic Data Guidelines

## Data Creation Rules
| Rule | Description |
|---|---|
| Synthetic identities only | Use fictitious names, sites, and contact identifiers |
| Plausible product naming | Use realistic dosage forms and strengths |
| Representative issue language | Include common quality complaint phrasing |
| Structured variability | Vary complaint detail completeness to test AI robustness |

## Required Scenario Coverage
| Category | Example Pattern |
|---|---|
| Packaging failure | Broken blister seal, leaked bottle cap |
| Product appearance | Discoloration, visible particles, unusual odor |
| Label mismatch | Incorrect strength or missing expiry label |
| Handling stability concern | Clumping under normal storage condition report |

## Synthetic Complaint Example Set
| Scenario Ref | Example Narrative |
|---|---|
| DEMO-001 | "Amoxicillin 500 mg capsules from batch AMX2405 have strong sulfur smell and slight black specks." |
| DEMO-002 | "Three syrup bottles from lot CFX991 showed cap leakage on shelf within 5 days." |
| DEMO-003 | "Outer carton says 50 mg but blister print reads 25 mg for product line." |

## Data Quality Checklist
1. Each scenario includes product, issue description, and source profile.
2. At least one scenario includes ambiguous wording for correction testing.
3. At least two scenarios are intentionally similar to test duplicate detection.
4. PDF text variants include line breaks and formatting noise.

## Design Decisions
- Keep narrative language close to real QA reporting style.
- Ensure demo data includes both clear and ambiguous extraction targets.
- Pair each scenario with expected AI and human review outcomes.
