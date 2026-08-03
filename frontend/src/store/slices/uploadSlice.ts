import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import apiClient from '../../api/client';
import type { UploadOut } from '../../types/complaint';

interface UploadState {
  uploading: boolean;
  progress: number;
  error: string | null;
  lastUpload: UploadOut | null;
}

const initialState: UploadState = {
  uploading: false,
  progress: 0,
  error: null,
  lastUpload: null,
};

export const uploadFile = createAsyncThunk(
  'upload/file',
  async (file: File, { rejectWithValue }) => {
    const formData = new FormData();
    formData.append('file', file);
    const resp = await apiClient.post<UploadOut>('/api/complaints/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      onUploadProgress: (e) => {
        // progress will be tracked via the promise lifecycle
      },
    });
    return resp.data;
  },
);

const uploadSlice = createSlice({
  name: 'upload',
  initialState,
  reducers: {
    resetUpload(state) {
      state.uploading = false;
      state.progress = 0;
      state.error = null;
      state.lastUpload = null;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(uploadFile.pending, (state) => {
        state.uploading = true;
        state.progress = 0;
        state.error = null;
      })
      .addCase(uploadFile.fulfilled, (state, action) => {
        state.uploading = false;
        state.progress = 100;
        state.lastUpload = action.payload;
      })
      .addCase(uploadFile.rejected, (state, action) => {
        state.uploading = false;
        state.error = action.error.message ?? 'Upload failed';
      });
  },
});

export const { resetUpload } = uploadSlice.actions;
export default uploadSlice.reducer;
