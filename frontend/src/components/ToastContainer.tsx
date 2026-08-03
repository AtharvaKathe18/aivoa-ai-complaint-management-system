import { useEffect, useRef } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { RootState } from '../store/store';
import { removeToast } from '../store/slices/uiSlice';
import type { AppDispatch } from '../store/store';

export default function ToastContainer() {
  const toasts = useSelector((state: RootState) => state.ui.toasts);
  const dispatch = useDispatch<AppDispatch>();
  const timers = useRef<Record<string, number>>({});

  useEffect(() => {
    toasts.forEach((toast) => {
      if (!timers.current[toast.id]) {
        timers.current[toast.id] = window.setTimeout(() => {
          dispatch(removeToast(toast.id));
          delete timers.current[toast.id];
        }, toast.duration ?? 5000);
      }
    });
    return () => {
      Object.values(timers.current).forEach((t) => clearTimeout(t));
      Object.keys(timers.current).forEach((k) => delete timers.current[k]);
    };
  }, [toasts, dispatch]);

  if (toasts.length === 0) return null;

  const getTypeColor = (type: string) => {
    switch (type) {
      case 'success': return 'bg-green-100 border-green-500 text-green-800';
      case 'error': return 'bg-red-100 border-red-500 text-red-800';
      case 'warning': return 'bg-amber-100 border-amber-500 text-amber-800';
      default: return 'bg-blue-100 border-blue-500 text-blue-800';
    }
  };

  return (
    <div className="fixed bottom-4 right-4 z-50 space-y-2 w-80">
      {toasts.map((toast) => (
        <div
          key={toast.id}
          className={`p-3 rounded-lg border-l-4 shadow-md animate-fade-in ${getTypeColor(toast.type)}`}
        >
          <div className="font-medium">{toast.title}</div>
          <div className="text-sm mt-0.5">{toast.message}</div>
        </div>
      ))}
    </div>
  );
}
