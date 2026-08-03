import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import apiClient from '../../api/client';
import type { RiskOut, SummaryOut, CapaOut, RootCauseOut, DuplicateOut, ChatResponse } from '../../types/complaint';

interface AIState {
  extraction: any | null;
  risk: RiskOut | null;
  summary: SummaryOut | null;
  capa: CapaOut | null;
  rootCause: RootCauseOut | null;
  duplicates: DuplicateOut | null;
  loading: boolean;
  error: string | null;
}

const initialState: AIState = {
  extraction: null,
  risk: null,
  summary: null,
  capa: null,
  rootCause: null,
  duplicates: null,
  loading: false,
  error: null,
};

// --- Thunks ---

export const runExtraction = createAsyncThunk(
  'ai/extract',
  async (payload: { complaintId: string; text?: string }, { rejectWithValue }) => {
    const resp = await apiClient.post(`/api/complaints/${payload.complaintId}/extract`, payload.text ? { text: payload.text } : undefined);
    return resp.data;
  },
);

export const fetchRisk = createAsyncThunk(
  'ai/risk',
  async (complaintId: string) => {
    const resp = await apiClient.post<RiskOut>(`/api/complaints/${complaintId}/risk`);
    return resp.data;
  },
);

export const fetchSummary = createAsyncThunk(
  'ai/summary',
  async (complaintId: string) => {
    const resp = await apiClient.post<SummaryOut>(`/api/complaints/${complaintId}/summary`);
    return resp.data;
  },
);

export const fetchCapa = createAsyncThunk(
  'ai/capa',
  async (complaintId: string) => {
    const resp = await apiClient.post<CapaOut>(`/api/complaints/${complaintId}/capa`);
    return resp.data;
  },
);

export const fetchRootCause = createAsyncThunk(
  'ai/rootCause',
  async (complaintId: string) => {
    const resp = await apiClient.post<RootCauseOut>(`/api/complaints/${complaintId}/root-cause`);
    return resp.data;
  },
);

export const fetchDuplicates = createAsyncThunk(
  'ai/duplicates',
  async (complaintId: string) => {
    const resp = await apiClient.get<DuplicateOut>(`/api/complaints/${complaintId}/duplicates`);
    return resp.data;
  },
);

export const chatWithCopilot = createAsyncThunk(
  'ai/chat',
  async (payload: { complaintId: string; message: string }) => {
    const resp = await apiClient.post<ChatResponse>(
      `/api/complaints/${payload.complaintId}/chat`,
      { role: 'user', content: payload.message },
    );
    return resp.data;
  },
);

// --- Slice ---

const aiSlice = createSlice({
  name: 'ai',
  initialState,
  reducers: {
    clearAIState(state) {
      state.extraction = null;
      state.risk = null;
      state.summary = null;
      state.capa = null;
      state.rootCause = null;
      state.duplicates = null;
      state.error = null;
    },
    setExtraction(state, action) {
      state.extraction = action.payload;
    },
    clearError(state) {
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(runExtraction.pending, (state) => { state.loading = true; })
      .addCase(runExtraction.fulfilled, (state, action) => {
        state.loading = false;
        state.extraction = action.payload;
        if (action.payload?.ai_summary) {
          state.summary = { narrative: action.payload.ai_summary, key_facts: {}, confidence: 0.9 };
        }
      })
      .addCase(runExtraction.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message ?? 'Extraction failed';
      });

    builder
      .addCase(fetchRisk.fulfilled, (state, action) => { state.risk = action.payload; })
      .addCase(fetchRisk.rejected, (state, action) => { state.error = action.error.message ?? 'Risk assessment failed'; });

    builder
      .addCase(fetchSummary.fulfilled, (state, action) => { state.summary = action.payload; })
      .addCase(fetchSummary.rejected, (state, action) => { state.error = action.error.message ?? 'Summary failed'; });

    builder
      .addCase(fetchCapa.fulfilled, (state, action) => { state.capa = action.payload; })
      .addCase(fetchCapa.rejected, (state, action) => { state.error = action.error.message ?? 'CAPA failed'; });

    builder
      .addCase(fetchRootCause.fulfilled, (state, action) => { state.rootCause = action.payload; })
      .addCase(fetchRootCause.rejected, (state, action) => { state.error = action.error.message ?? 'Root cause failed'; });

    builder
      .addCase(fetchDuplicates.fulfilled, (state, action) => { state.duplicates = action.payload; })
      .addCase(fetchDuplicates.rejected, (state, action) => { state.error = action.error.message ?? 'Duplicate detection failed'; });
  },
});

export const { clearAIState, setExtraction, clearError } = aiSlice.actions;
export default aiSlice.reducer;
