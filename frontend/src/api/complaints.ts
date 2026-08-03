/**
 * Axios API service layer for AIVOA frontend.
 * Wraps apiClient with typed methods matching the backend REST API surface.
 */
import apiClient from './client';
import type {
  ComplaintOut,
  ComplaintDetail,
  RiskOut,
  SummaryOut,
  CapaOut,
  RootCauseOut,
  DuplicateOut,
  UploadOut,
  ChatResponse,
  SaveOut,
} from '../types/complaint';

export const api = {
  // Health
  health: () => apiClient.get<{ status: string }>('/health').then((r: any) => r.data),

  // Text-only complaint creation
  createTextComplaint: (text: string, source?: string, customerName?: string) =>
    apiClient.post<ComplaintDetail>('/api/complaints/text', {
      text, source, customer_name: customerName,
    }).then((r: any) => r.data),

  // File upload (text or PDF)
  uploadFile: (file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    return apiClient.post<UploadOut>('/api/complaints/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    }).then((r: any) => r.data);
  },

  // Run AI extraction workflow
  extract: (complaintId: string, text?: string) =>
    apiClient.post<ComplaintDetail>(`/api/complaints/${complaintId}/extract`, text ? { text } : undefined)
      .then((r: any) => r.data),

  // Conversational corrections
  applyCorrections: (complaintId: string, message: string) =>
    apiClient.post<ComplaintDetail>(`/api/complaints/${complaintId}/corrections`, { complaint_id: complaintId, message })
      .then((r: any) => r.data),

  // AI Copilot chat
  chat: (complaintId: string, message: string) =>
    apiClient.post<ChatResponse>(`/api/complaints/${complaintId}/chat`, { role: 'user', content: message })
      .then((r: any) => r.data),

  // Risk assessment
  risk: (complaintId: string) =>
    apiClient.post<RiskOut>(`/api/complaints/${complaintId}/risk`).then((r: any) => r.data),

  // Summary
  summary: (complaintId: string) =>
    apiClient.post<SummaryOut>(`/api/complaints/${complaintId}/summary`).then((r: any) => r.data),

  // CAPA
  capa: (complaintId: string) =>
    apiClient.post<CapaOut>(`/api/complaints/${complaintId}/capa`).then((r: any) => r.data),

  // Root cause
  rootCause: (complaintId: string) =>
    apiClient.post<RootCauseOut>(`/api/complaints/${complaintId}/root-cause`).then((r: any) => r.data),

  // Save
  save: (complaintId: string) =>
    apiClient.post<SaveOut>(`/api/complaints/${complaintId}/save`).then((r: any) => r.data),

  // List complaints
  listComplaints: (params?: { skip?: number; limit?: number; status?: string }) =>
    apiClient.get<ComplaintOut[]>('/api/complaints', { params })
      .then((r: any) => r.data),

  // Get complaint detail
  getComplaint: (complaintId: string) =>
    apiClient.get<ComplaintDetail>(`/api/complaints/${complaintId}`).then((r: any) => r.data),

  // Get history (audit + AI trace)
  getHistory: (complaintId: string) =>
    apiClient.get(`/api/complaints/${complaintId}/history`).then((r: any) => r.data),

  // Get duplicates
  getDuplicates: (complaintId: string) =>
    apiClient.get<DuplicateOut>(`/api/complaints/${complaintId}/duplicates`).then((r: any) => r.data),
};
