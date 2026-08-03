/**
 * TypeScript type definitions for AIVOA frontend.
 * Mirrors the backend Pydantic schemas in backend/app/schemas/complaint.py.
 */

export interface ComplaintField {
  name: string;
  value: any;
  confidence?: number;
  evidence?: string;
  is_critical?: boolean;
}

export interface ComplaintDraft {
  complaint_id: string;
  fields: ComplaintField[];
  missing_fields: string[];
  warnings: string[];
  confidence: number;
}

export interface RiskOut {
  ai_risk_level: 'Low' | 'Medium' | 'High';
  rationale: string;
  escalation_required: boolean;
  confidence: number;
  risk_factors: string[];
}

export interface SummaryOut {
  narrative: string;
  key_facts: Record<string, any>;
  confidence: number;
}

export interface CapaAction {
  action: string;
  justification: string;
}

export interface CapaOut {
  containment: CapaAction[];
  corrective: CapaAction[];
  preventive: CapaAction[];
  confidence: number;
  justification?: string;
}

export interface RootCauseOut {
  root_cause: string;
  contributing_factors: string[];
  confidence: number;
  recommendation?: string;
}

export interface DuplicateCandidate {
  matched_complaint_id: string;
  matched_complaint_number: string;
  similarity_score: number;
  reason: string;
}

export interface DuplicateOut {
  has_likely_duplicate: boolean;
  top_candidates: DuplicateCandidate[];
  review_required: boolean;
  confidence: number;
}

export interface SaveOut {
  status: string;
  complaint_id: string;
  complaint_number: string;
  ai_run_id: string;
  audit_event_count: number;
}

export interface UploadOut {
  complaint_id: string;
  file_name: string;
  file_size_bytes: number;
  file_mime_type: string;
  extracted_text: string | null;
  ocr_confidence: number | null;
}

export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
}

export interface ChatResponse {
  complaint_id: string;
  reply: string;
  applied_corrections: Record<string, any>[];
  regenerate_required: string[];
}

export type WorkflowStatus =
  | 'draft'
  | 'pending_triage'
  | 'under_review'
  | 'ready_to_commit'
  | 'saved';

export interface ComplaintOut {
  complaint_id: string;
  complaint_number: string;
  product_name: string | null;
  batch_lot_number: string | null;
  defect_summary: string | null;
  issue_category: string | null;
  workflow_status: WorkflowStatus;
  created_at: string | null;
}

export interface ComplaintDetail {
  complaint_id: string;
  complaint_number: string;
  raw_input_text: string | null;
  complaint_source: string | null;
  customer_name: string | null;
  product_name: string | null;
  product_strength_grade: string | null;
  batch_lot_number: string | null;
  manufacturing_date: string | null;
  expiry_date: string | null;
  affected_quantity: string | null;
  issue_category: string | null;
  defect_summary: string | null;
  severity_level: string | null;
  priority_level: string | null;
  workflow_status: WorkflowStatus;
  ai_summary: string | null;
  capa_recommendations: Record<string, any> | null;
  root_cause_analysis: Record<string, any> | null;
  duplicate_info: Record<string, any> | null;
  created_at: string | null;
  committed_at: string | null;
}

export interface AITraceEntry {
  timestamp: string | null;
  agent_name: string;
  status: string;
  confidence: number | null;
  output: Record<string, any> | null;
}

export interface AuditEntry {
  timestamp: string | null;
  actor_type: string;
  action_type: string;
  entity_type: string;
  change_reason: string | null;
  new_value: Record<string, any> | null;
}

export interface ComplaintHistory {
  complaint_id: string;
  complaint_number: string;
  workflow_status: WorkflowStatus;
  audit_trail: AuditEntry[];
  ai_trace: AITraceEntry[];
}

export type RootState = {
  complaint: ComplaintState;
  ai: AIState;
  history: HistoryState;
  upload: UploadState;
  ui: UIState;
};

export interface ComplaintState {
  current: ComplaintDetail | null;
  complaints: ComplaintOut[];
  loading: boolean;
  error: string | null;
}

export interface AIState {
  extraction: ComplaintDraft | null;
  risk: RiskOut | null;
  summary: SummaryOut | null;
  capa: CapaOut | null;
  rootCause: RootCauseOut | null;
  duplicates: DuplicateOut | null;
  loading: boolean;
  error: string | null;
}

export interface HistoryState {
  histories: Record<string, ComplaintHistory>;
  loading: boolean;
}

export interface UploadState {
  uploading: boolean;
  progress: number;
  error: string | null;
}

export interface UIState {
  sidebarOpen: boolean;
  toasts: ToastMessage[];
}

export interface ToastMessage {
  id: string;
  type: 'success' | 'error' | 'warning' | 'info';
  title: string;
  message: string;
  duration?: number;
}
