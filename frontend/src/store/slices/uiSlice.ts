import { createSlice, PayloadAction, nanoid } from '@reduxjs/toolkit';
import type { ToastMessage, UIState } from '../../types/complaint';

const initialState: UIState = {
  sidebarOpen: false,
  toasts: [],
};

const uiSlice = createSlice({
  name: 'ui',
  initialState,
  reducers: {
    toggleSidebar(state) {
      state.sidebarOpen = !state.sidebarOpen;
    },
    setSidebarOpen(state, action: PayloadAction<boolean>) {
      state.sidebarOpen = action.payload;
    },
    addToast(
      state,
      action: PayloadAction<{ type: ToastMessage['type']; title: string; message: string; duration?: number }>,
    ) {
      state.toasts.push({
        id: nanoid(),
        type: action.payload.type,
        title: action.payload.title,
        message: action.payload.message,
        duration: action.payload.duration ?? 5000,
      });
    },
    removeToast(state, action: PayloadAction<string>) {
      state.toasts = state.toasts.filter((t) => t.id !== action.payload);
    },
  },
});

export const { toggleSidebar, setSidebarOpen, addToast, removeToast } = uiSlice.actions;
export default uiSlice.reducer;
