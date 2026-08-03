import { useEffect, useState } from 'react';
import apiClient from '../api/client';
import type { ComplaintOut } from '../types/complaint';
import StatusBadge from '../components/StatusBadge';
import Loading from '../components/Loading';

export default function ComplaintHistoryPage() {
  const [complaints, setComplaints] = useState<ComplaintOut[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [history, setHistory] = useState<any>(null);
  const [historyLoading, setHistoryLoading] = useState(false);

  useEffect(() => {
    apiClient.get<ComplaintOut[]>('/api/complaints')
      .then(r => setComplaints(r.data)).catch(() => setComplaints([]))
      .finally(() => setLoading(false));
  }, []);

  const loadHistory = async (id: string) => {
    setSelectedId(id);
    setHistoryLoading(true);
    try {
      const resp = await apiClient.get(`/api/complaints/${id}/history`);
      setHistory(resp.data);
    } catch {
      setHistory(null);
    } finally {
      setHistoryLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-900">Complaint History</h1>

      {loading ? <Loading label="Loading complaints..." /> : complaints.length === 0 ? (
        <div className="card text-center py-12">
          <p className="text-gray-500">No complaints found.</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Complaint list */}
          <div className="overflow-y-auto max-h-[500px]">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b">
                  <th className="text-left py-2">Complaint #</th>
                  <th className="text-left py-2">Status</th>
                  <th className="text-left py-2">Created</th>
                </tr>
              </thead>
              <tbody>
                {complaints.map((c) => (
                  <tr key={c.complaint_id} className="border-b hover:bg-gray-50">
                    <td className="py-2">{c.complaint_number}</td>
                    <td className="py-2"><StatusBadge status={c.workflow_status} size="sm" /></td>
                    <td className="py-2 text-gray-500">{new Date(c.created_at || '').toLocaleDateString()}</td>
                    <td className="py-2 text-center">
                      <button
                        onClick={() => loadHistory(c.complaint_id)}
                        className="text-primary-600 hover:text-primary-800 text-xs font-medium"
                      >
                        View Trace
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* History detail */}
          <div>
            {historyLoading ? <Loading label="Loading trace..." /> : history ? (
              <div className="space-y-4">
                <div className="card">
                  <h3 className="font-semibold">Audit Trail ({history.audit_trail?.length || 0} events)</h3>
                  <div className="space-y-2 mt-2 max-h-60 overflow-y-auto">
                    {history.audit_trail?.map((a: any, i: number) => (
                      <div key={i} className="text-xs border-l-2 border-gray-200 pl-2">
                        <span className="font-medium">{a.action_type}</span>
                        <div className="text-gray-500">{new Date(a.timestamp).toLocaleString()}</div>
                      </div>
                    ))}
                  </div>
                </div>
                <div className="card">
                  <h3 className="font-semibold">AI Trace ({history.ai_trace?.length || 0} runs)</h3>
                  <div className="space-y-2 mt-2 max-h-60 overflow-y-auto">
                    {history.ai_trace?.map((a: any, i: number) => (
                      <div key={i} className="text-xs border-l-2 border-primary-200 pl-2">
                        <span className="font-medium">{a.agent_name}</span>
                        <div className="text-gray-500">Status: {a.status} | Confidence: {(a.confidence * 100).toFixed(0)}%</div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            ) : (
              <div className="card text-center py-8 text-gray-400">
                Select a complaint to view its audit and AI trace history.
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
