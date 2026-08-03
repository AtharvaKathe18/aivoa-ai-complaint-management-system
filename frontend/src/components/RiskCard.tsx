import type { RiskOut } from '../types/complaint';

interface RiskCardProps {
  risk?: RiskOut | null;
  onAssess?: () => void;
  loading?: boolean;
}

const riskColors = {
  High: 'bg-red-50 border-red-200 text-red-800',
  Medium: 'bg-amber-50 border-amber-200 text-amber-800',
  Low: 'bg-green-50 border-green-200 text-green-800',
  Unknown: 'bg-gray-50 border-gray-200 text-gray-600',
};

export default function RiskCard({ risk, onAssess, loading }: RiskCardProps) {
  const riskLevel = (risk?.ai_risk_level as keyof typeof riskColors) || 'Unknown';
  const colors = riskColors[riskLevel];

  return (
    <div className={`card ${colors} border`}>
      <div className="flex items-center justify-between">
        <h3 className="text-lg font-semibold">Risk Assessment</h3>
        {onAssess && (
          <button
            onClick={onAssess}
            disabled={loading}
            className="btn btn-primary text-sm"
          >
            {loading ? 'Assessing...' : 'Re-assess'}
          </button>
        )}
      </div>
      {risk ? (
        <div className="mt-3 space-y-2">
          <div className="flex items-center gap-2">
            <span className="font-medium">Level:</span>
            <span className={`px-2 py-0.5 rounded text-sm font-medium ${colors}`}>{risk.ai_risk_level}</span>
          </div>
          <p className="text-sm">{risk.rationale}</p>
          {risk.risk_factors.length > 0 && (
            <div>
              <span className="text-xs font-medium">Risk Factors:</span>
              <div className="flex flex-wrap gap-1 mt-1">
                {risk.risk_factors.map((f) => (
                  <span key={f} className="text-xs bg-white/50 px-2 py-0.5 rounded">{f}</span>
                ))}
              </div>
            </div>
          )}
          {risk.escalation_required && (
            <div className="text-xs font-medium text-red-600 mt-2">⚠ Escalation required</div>
          )}
          <div className="text-xs opacity-70">Confidence: {(risk.confidence * 100).toFixed(0)}%</div>
        </div>
      ) : (
        <p className="text-sm mt-2">No risk assessment yet. Click above to generate.</p>
      )}
    </div>
  );
}
