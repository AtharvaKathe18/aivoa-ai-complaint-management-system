# Regulatory Framework

## Regulatory Orientation
This project is designed as a quality-support application within a pharmaceutical environment. It does not replace formal quality procedures, but it must align with regulated documentation and traceability expectations.

## Applicable Standards and Guidance
| Regulation/Guidance | Relevance to System Design | Documentation Implication |
|---|---|---|
| 21 CFR Part 11 | Electronic records and auditability | Capture who changed what and when |
| EU GMP Annex 11 | Computerized systems in GMP scope | Define roles, controls, and validation evidence |
| ICH Q10 | Pharmaceutical quality system lifecycle | Structured complaint handling and CAPA linkage |
| GAMP 5 principles | Risk-based computerized system validation | Document intended use, controls, and test evidence |

## Regulatory Design Decisions
1. AI outputs are treated as decision-support suggestions, not final decisions.
2. Human reviewer confirmation is required before complaint closure.
3. Audit trail includes AI extraction version and correction history.
4. Risk assessment results include rationale text for review context.

## Compliance Data Points
| Data Point | Why Required |
|---|---|
| Complaint source and received date | Intake traceability |
| Product and batch identification | Investigation and potential recall scope |
| AI model/version metadata | Explainability and reproducibility |
| User correction history | Reviewer accountability |

## Example Compliance Scenario
A complaint is initially classified by AI as Medium risk due to packaging damage. During review, the investigator identifies contamination mention in attached PDF text and changes risk to High. The system must store:
- Original AI classification and timestamp.
- Reviewer change and reason.
- Escalation action and owner.

## Open Compliance Questions
- Which records must be retained longest for local regulatory expectations?
- Which user roles can override AI risk classification?
- What minimum evidence is required for prompt version change approval?
