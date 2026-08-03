import { useFileUpload } from '../hooks/useFileUpload';
import type { UploadState } from '../types/complaint';

interface UploadComponentProps {
  onUploadComplete?: (result: any) => void;
}

export default function UploadComponent({ onUploadComplete }: UploadComponentProps) {
  const { uploadFile, uploading, progress, error } = useFileUpload();

  const handleFileSelect = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    const result = await uploadFile(file);
    if (result && onUploadComplete) {
      onUploadComplete(result);
    }
  };

  return (
    <div className="border-2 border-dashed border-gray-300 rounded-lg p-6 text-center hover:border-primary-400 transition-colors">
      <UploadIcon className="h-10 w-10 text-gray-400 mx-auto mb-2" />
      <label className="cursor-pointer">
        <span className="text-sm font-medium text-primary-600">Upload a file</span>
        <input
          type="file"
          className="hidden"
          accept=".txt,.pdf,application/pdf,text/plain"
          onChange={handleFileSelect}
          disabled={uploading}
        />
      </label>
      <p className="text-xs text-gray-500 mt-1">PDF or text file</p>
      {uploading && (
        <div className="mt-3">
          <div className="w-full bg-gray-200 rounded-full h-2">
            <div className="bg-primary-600 h-2 rounded-full transition-all" style={{ width: `${progress}%` }} />
          </div>
          <span className="text-xs text-gray-500">{progress}%</span>
        </div>
      )}
      {error && <p className="text-xs text-red-600 mt-2">{error}</p>}
    </div>
  );
}

function UploadIcon({ className }: { className?: string }) {
  return (
    <svg className={className} fill="none" stroke="currentColor" viewBox="0 0 24 24">
      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
        d="M7 16a4 4 0 01-.88-7.89 5 5 0 119.92-.12A4.5 4.5 0 0117 16H7" />
      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
        d="M10 14l2-2m0 0l2 2m-2-2v6" />
    </svg>
  );
}
