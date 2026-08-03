# Wireframe Notes

## Styling Baseline
| UI Aspect | Decision |
|---|---|
| Typography | Google Inter for all body and form text |
| Density | Medium-density forms with clear section grouping |
| Color semantics | Distinct colors for risk labels: low, medium, high |
| Validation cues | Inline field-level warnings and required-state markers |

## Wireframe Set
| ID | Wireframe Name | Objective |
|---|---|---|
| WF-01 | Complaint Intake Form | Capture raw complaint via text/PDF |
| WF-02 | AI Extraction Review | Compare extracted fields to source evidence |
| WF-03 | Conversation Correction Panel | Apply natural-language corrections |
| WF-04 | Risk and CAPA Workspace | Review and select final risk/CAPA |
| WF-05 | Duplicate Detection Modal | Inspect similar complaint records |
| WF-06 | Final Summary and Save | Confirm and persist complaint |

## Layout Notes by Screen
### WF-01 Complaint Intake Form
- Left panel: complaint text input and PDF upload.
- Right panel: metadata fields (source, date, reporter type).
- Action: Run AI extraction.

### WF-02 AI Extraction Review
- Sectioned form: product, batch, issue details, impact details.
- Confidence badges per field.
- Source snippet preview for reviewer validation.

### WF-03 Conversational Correction Panel
- Chat thread on right side linked to active field updates.
- Quick actions: apply correction, undo, regenerate summary.

### WF-04 Risk and CAPA Workspace
- Risk card with rationale and escalation indicator.
- CAPA recommendations table with selectable actions.

### WF-05 Duplicate Detection Modal
- List of similar complaints with product, batch, and issue overlap highlights.
- Reviewer can mark as duplicate-related or continue as unique complaint.

### WF-06 Final Summary and Save
- Final structured review table.
- Save blocked until required fields and approval conditions are met.

## Example Microcopy
| Context | Suggested Text |
|---|---|
| AI extraction button | "Extract complaint details" |
| Correction prompt hint | "Tell me what to fix, for example: change batch to AMX2405" |
| Duplicate warning | "Similar complaint records found. Review before saving." |
