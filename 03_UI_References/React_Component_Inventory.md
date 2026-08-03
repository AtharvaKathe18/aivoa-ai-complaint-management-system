# Reusable React Component Inventory (No Code)

## Purpose
Reusable component inventory derived from the provided screenshots, intended for React + Redux implementation planning.

## A) Layout and Shell Components
| Component Name | Purpose | Reuse Scope | Key Variants |
|---|---|---|---|
| AppShell | Top-level page frame | All screens | Marketing shell, Product shell |
| SectionContainer | Standard width + spacing wrapper | Marketing sections | Default, compact |
| SplitPaneWorkspace | Two-pane complaint + copilot layout | Complaint module | 60/40, 65/35, responsive stacked |
| CardGrid | Uniform card layout | Problem/capability/feature blocks | 2-col, 3-col |
| ComparisonGrid | Legacy vs platform side-by-side rows | Comparison page | With icons, with badges |

## B) Navigation Components
| Component Name | Purpose | Reuse Scope | Key Variants |
|---|---|---|---|
| ModuleSidebarNav | Left module navigation list | Platform workspace views | Collapsed, expanded |
| SectionStepper | Numbered stage guide for forms | Complaint form | Horizontal, vertical |
| StatusChip | Display workflow state | Form header, cards | Pending, Ready, Success, Warning |

## C) Typography and Content Components
| Component Name | Purpose | Reuse Scope | Key Variants |
|---|---|---|---|
| DisplayHeadline | Large hero/section title | Marketing sections | Centered, left-aligned |
| SectionTitle | Card/module/form section headings | All screens | With subtitle, without subtitle |
| HelperText | Guidance and hint text | Forms, copilot panel | Neutral, caution |
| MetricStatCard | KPI/metric summary block | Hero and dashboards | Single metric, grouped metrics |

## D) Form Components
| Component Name | Purpose | Reuse Scope | Key Variants |
|---|---|---|---|
| ComplaintForm | Parent structured complaint form | Complaint module | Empty, AI-filled, corrected |
| FormSection | Numbered logical grouping | Complaint form | Collapsible, fixed |
| FieldLabel | Standardized label display | All fields | Required, optional |
| TextInputField | Single-line value entry/display | Most complaint fields | Read-only, editable, AI-pending |
| SelectField | Controlled option selection | Classification fields | Single-select |
| TextAreaField | Multi-line narrative field | Defect summary/description | Compact, expanded |
| DateField | Date entry/display | Manufacturing/expiry fields | Date picker, text fallback |
| InlineValidationMessage | Per-field feedback | Form validation | Info, warning, error |
| FormActionBar | Primary/secondary form actions | Form footer | Save + reset, save only |

## E) AI Copilot Components
| Component Name | Purpose | Reuse Scope | Key Variants |
|---|---|---|---|
| CopilotPanel | Container for AI interaction | Complaint module | Expanded, collapsed |
| CopilotHeader | Assistant title and usage hint | Copilot panel | Default, with status dot |
| UploadDropzone | Upload entry point for complaint docs | Copilot panel | Drag-drop, click upload |
| PasteTextInputCard | Manual complaint text entry prompt | Copilot panel | Inline, modal |
| MessageThread | Conversation transcript renderer | Copilot panel | Auto-scroll, grouped by sender |
| MessageBubble | Individual message display | Copilot panel | Assistant, user, system |
| AttachmentCard | File reference in thread | Copilot panel | PDF, DOC, image |
| TypingOrProgressIndicator | AI processing status | Copilot panel | Typing, extraction percent |
| MessageComposer | User correction input | Copilot panel | Send enabled/disabled |
| SuggestedActionPill | Quick prompt helpers | Copilot panel | Prebuilt correction intents |

## F) Data/Insight Components
| Component Name | Purpose | Reuse Scope | Key Variants |
|---|---|---|---|
| CapabilityCard | Module feature highlight | Marketing capability section | Small, large |
| ProblemCard | Pain-point statement card | Problem section | Emphasis, standard |
| StepCard | Numbered process explanation | How-it-works section | Step 1-4 |
| ComparisonRow | Legacy vs AI improvement line item | Comparison section | Positive/negative icons |

## G) Feedback and State Components
| Component Name | Purpose | Reuse Scope | Key Variants |
|---|---|---|---|
| LoadingSkeletonBlock | Placeholder while awaiting extraction | Form and copilot | Field skeleton, card skeleton |
| EmptyStatePanel | No data / no chat state | Copilot and lists | Instructional, action-oriented |
| ToastNotification | Short success/error confirmation | Global UI | Success, error, warning |
| CommitReadinessBadge | Signals finalization readiness | Complaint form header | Pending triage, ready to commit |

## H) State Ownership Recommendation (Redux-Friendly)
| Domain Slice | UI Components Primarily Reading It |
|---|---|
| complaintDraft | ComplaintForm, FormSection, TextInputField, SelectField |
| aiConversation | CopilotPanel, MessageThread, MessageComposer |
| extractionStatus | TypingOrProgressIndicator, LoadingSkeletonBlock, StatusChip |
| riskAndAssessment | FormSection, CommitReadinessBadge |
| duplicateMatches | Potential duplicate list/modal components |
| workflowState | StatusChip, CommitReadinessBadge, FormActionBar |

## I) Reuse Priority (Build Order)
| Priority | Components |
|---|---|
| P1 | SplitPaneWorkspace, ComplaintForm, TextInputField, CopilotPanel, MessageThread, MessageComposer, StatusChip |
| P2 | UploadDropzone, SelectField, TextAreaField, FormActionBar, AttachmentCard |
| P3 | ComparisonRow, CapabilityCard, MetricStatCard, StepCard, ToastNotification |

## J) Accessibility and UX Baseline
| Area | Requirement for Reuse |
|---|---|
| Labels | Every input has visible label and semantic association |
| Keyboard support | Full tab sequence across form and chat composer |
| Status feedback | Non-color cues for pending/ready/error states |
| Contrast | Ensure text and border contrast on light surfaces |
| Message updates | Announce new assistant messages appropriately |

## Summary
This inventory is optimized for a form-plus-copilot product pattern. It allows independent implementation of layout primitives, form primitives, and AI conversation primitives while preserving consistent UX across the complaint workflow.
