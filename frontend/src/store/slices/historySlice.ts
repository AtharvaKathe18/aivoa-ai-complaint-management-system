import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import apiClient from '../../api/client';
import type { ComplaintHistory } from '../../types/complaint';

interface HistoryState {
  histories: Record<string, ComplaintHistory>;
  loading: boolean;
  error: string | null;
}

const initialState: HistoryState = {
  histories: {},
  loading: false,
  error: null,
};

export const fetchHistory = createAsyncThunk(
  'history/fetch',
  async (complaintId: string) => {
    const resp = await apiClient.get(`/api/complaints/${complaintId}/history`);
    return resp.data as ComplaintHistory;
  },
);

const historySlice = createSlice({
  name: 'history',
  initialState,
  reducers: {
    clearHistory(state) {
      state.histories = {};
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchHistory.pending, (state) => { state.loading = true; })
      .addCase(fetchHistory.fulfilled, (state, action) => {
        state.loading = false;
        state.histories[action.meta.arg] = action.payload;
      })
      .addCase(fetchHistory.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message ?? 'Failed to fetch history';
      });
  },
});

export const { clearHistory } = historySlice.actions;
export default historySlice.reducer;
