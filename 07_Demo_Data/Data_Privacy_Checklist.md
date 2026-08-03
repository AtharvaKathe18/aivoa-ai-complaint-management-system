# Data Privacy Checklist

## Privacy and Data Handling Checklist
| Item | Requirement | Verification Method | Status |
|---|---|---|---|
| DP-01 | No real patient names in demo data | Manual data review | Planned |
| DP-02 | No actual phone/email identifiers | Pattern scan and reviewer check | Planned |
| DP-03 | Source files are synthetic only | File provenance confirmation | Planned |
| DP-04 | Reporter identity represented by role labels | Dataset field review | Planned |
| DP-05 | No external distribution of raw demo documents | Access controls and usage notes | Planned |

## Data Minimization Rules
1. Include only fields needed for workflow demonstration.
2. Avoid unnecessary personal or location details.
3. Use fictional organization names for reporter sources.

## Example Sanitization Mapping
| Original-Like Value | Sanitized Demo Value |
|---|---|
| "City Care Hospital, Dr. Anita Rao" | "Regional Hospital A, Pharmacist User" |
| "Patient John D" | "Patient Reference P-01" |

## Approval Record
| Reviewer Role | Review Scope | Decision |
|---|---|---|
| QA Reviewer | Scenario realism and suitability | Pending |
| Compliance Reviewer | Privacy and synthetic data compliance | Pending |
