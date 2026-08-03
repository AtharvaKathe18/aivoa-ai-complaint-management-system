import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import apiClient from '../../api/client';
import type { ComplaintOut, ComplaintDetail } from '../../types/complaint';

interface ComplaintState {
  current: ComplaintDetail | null;
  complaints: ComplaintOut[];
  loading: boolean;
  error: string | null;
}

const initialState: ComplaintState = {
  current: null,
  complaints: [],
  loading: false,
  error: null,
};

// --- Thunks ---

export const fetchComplaints = createAsyncThunk(
  'complaint/fetchAll',
  async (params?: { status?: string }, { rejectWithValue }) => {
    const resp = await apiClient.get<ComplaintOut[]>('/api/complaints', { params });
    return resp.data;
  },
);

export const fetchComplaint = createAsyncThunk(
  'complaint/fetchById',
  async (complaintId: string, { rejectWithValue }) => {
    const resp = await apiClient.get<ComplaintDetail>(`/api/complaints/${complaintId}`);
    return resp.data;
  },
);

export const createTextComplaint = createAsyncThunk(
  'complaint/createText',
  async (payload: { text: string; source?: string; customer_name?: string }, { rejectWithValue }) => {
    const resp = await apiClient.post<ComplaintDetail>('/api/complaints/text', payload);
    return resp.data;
  },
);

export const saveComplaint = createAsyncThunk(
  'complaint/save',
  async (complaintId: string, { rejectWithValue }) => {
    const resp = await apiClient.post(`/api/complaints/${complaintId}/save`);
    return resp.data;
  },
);

// --- Slice ---

const complaintSlice = createSlice({
  name: 'complaint',
  initialState,
  reducers: {
    setCurrentComplaint(state, action) {
      state.current = action.payload;
    },
    clearCurrent(state) {
      state.current = null;
    },
    updateField(state, action) {
      if (state.current) {
        const { field, value } = action.payload;
        (state.current as any)[field] = value;
      }
    },
    clearError(state) {
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchComplaints.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchComplaints.fulfilled, (state, action) => {
        state.loading = false;
        state.complaints = action.payload;
      })
      .addCase(fetchComplaints.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message ?? 'Failed to fetch complaints';
      });

    builder
      .addCase(fetchComplaint.pending, (state) => {
        state.loading = true;
      })
      .addCase(fetchComplaint.fulfilled, (state, action) => {
        state.loading = false;
        state.current = action.payload;
      })
      .addCase(fetchComplaint.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message ?? 'Failed to fetch complaint';
      });

    builder
      .addCase(createTextComplaint.fulfilled, (state, action) => {
        state.current = action.payload;
        state.complaints.unshift(action.payload as unknown as ComplaintOut);
      })
      .addCase(saveComplaint.fulfilled, (state, action) => {
        if (state.current) {
          state.current.workflow_status = 'saved';
          state.current.committed_at = new Date().toISOString();
        }
      });
  },
});

export const { setCurrentComplaint, clearCurrent, updateField, clearError } = complaintSlice.actions;
export default complaintSlice.reducer;
