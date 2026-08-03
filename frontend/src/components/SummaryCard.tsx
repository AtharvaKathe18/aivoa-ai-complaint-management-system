import type { SummaryOut } from '../types/complaint';

interface SummaryCardProps {
  summary?: SummaryOut | null;
  onGenerate?: () => void;
  loading?: boolean;
}

export default function SummaryCard({ summary, onGenerate, loading }: SummaryCardProps) {
  return (
    <div className="card">
      <div className="flex items-center justify-between">
        <h3 className="text-lg font-semibold">Complaint Summary</h3>
        {onGenerate && (
          <button
            onClick={onGenerate}
            disabled={loading}
            className="btn btn-outline text-sm"
          >
            {loading ? 'Generating...' : 'Regenerate'}
          </button>
        )}
      </div>
      {summary ? (
        <div className="mt-3 space-y-3">
          <p className="text-sm text-gray-700 leading-relaxed">{summary.narrative}</p>
          {Object.keys(summary.key_facts || {}).length > 0 && (
            <div className="grid grid-cols-2 gap-2 text-xs">
              {Object.entries(summary.key_facts).map(([k, v]) => (
                <div key={k} className="bg-gray-50 px-2 py-1 rounded">
                  <span className="font-medium text-gray-600">{k}:</span> {String(v)}
                </div>
              ))}
            </div>
          )}
          <div className="text-xs opacity-70">Confidence: {(summary.confidence * 100).toFixed(0)}%</div>
        </div>
      ) : (
        <p className="text-sm text-gray-500 mt-2">No summary generated yet.</p>
      )}
    </div>
  );
}
