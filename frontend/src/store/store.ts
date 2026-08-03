import { configureStore } from '@reduxjs/toolkit';
import complaintReducer from './slices/complaintSlice';
import aiReducer from './slices/aiSlice';
import historyReducer from './slices/historySlice';
import uploadReducer from './slices/uploadSlice';
import uiReducer from './slices/uiSlice';

export const store = configureStore({
  reducer: {
    complaint: complaintReducer,
    ai: aiReducer,
    history: historyReducer,
    upload: uploadReducer,
    ui: uiReducer,
  },
  middleware: (getDefault) => getDefault().concat(),
});

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;
