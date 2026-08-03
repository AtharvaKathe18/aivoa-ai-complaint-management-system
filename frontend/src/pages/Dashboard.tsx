import { useEffect, useState } from 'react';
import { useAppDispatch } from '../hooks/useAppDispatch';
import apiClient from '../api/client';
import type { ComplaintOut } from '../types/complaint';
import StatusBadge from '../components/StatusBadge';
import { addToast } from '../store/slices/uiSlice';

export default function Dashboard() {
  const [complaints, setComplaints] = useState<ComplaintOut[]>([]);
  const [loading, setLoading] = useState(true);
  const dispatch = useAppDispatch();

  useEffect(() => {
    loadComplaints();
  }, []);

  const loadComplaints = async () => {
    setLoading(true);
    try {
      const resp = await apiClient.get<ComplaintOut[]>('/api/complaints');
      setComplaints(resp.data);
    } catch (err: any) {
      if (err.response?.status === 404) {
        // Backend not running — show empty state gracefully
        setComplaints([]);
      } else {
        dispatch(addToast({
          type: 'error', title: 'Error', message: 'Failed to load complaints',
        }));
      }
    } finally {
      setLoading(false);
    }
  };

  const handleNewTextComplaint = () => {
    const text = prompt('Enter complaint text:');
    if (!text) return;
    apiClient.post('/api/complaints/text', { text, source: 'text' })
      .then((resp) => {
        const id = resp.data.complaint_id;
        window.location.href = `/complaint/${id}`;
      })
      .catch(() => {
        dispatch(addToast({ type: 'error', title: 'Error', message: 'Failed to create complaint' }));
      });
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Complaint Dashboard</h1>
        <button className="btn btn-primary" onClick={handleNewTextComplaint}>
          + New Complaint (Text)
        </button>
      </div>

      {loading ? (
        <div className="text-center py-12 text-gray-400">Loading complaints...</div>
      ) : complaints.length === 0 ? (
        <div className="card text-center py-12">
          <span className="text-4xl mb-4">📋</span>
          <p className="text-gray-500">No complaints yet. Create your first complaint to get started.</p>
        </div>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full bg-white rounded-lg shadow-sm border border-gray-200 overflow-hidden">
            <thead className="bg-gray-50 border-b">
              <tr>
                <th className="text-left px-4 py-3 text-xs font-medium text-gray-500 uppercase">Complaint #</th>
                <th className="text-left px-4 py-3 text-xs font-medium text-gray-500 uppercase">Product</th>
                <th className="text-left px-4 py-3 text-xs font-medium text-gray-500 uppercase">Batch/Lot</th>
                <th className="text-left px-4 py-3 text-xs font-medium text-gray-500 uppercase">Defect</th>
                <th className="text-left px-4 py-3 text-xs font-medium text-gray-500 uppercase">Status</th>
                <th className="text-left px-4 py-3 text-xs font-medium text-gray-500 uppercase">Created</th>
                <th className="text-center px-4 py-3 text-xs font-medium text-gray-500 uppercase">Action</th>
              </tr>
            </thead>
            <tbody>
              {complaints.map((c) => (
                <tr key={c.complaint_id} className="border-b hover:bg-gray-50">
                  <td className="px-4 py-3 text-sm font-medium">{c.complaint_number}</td>
                  <td className="px-4 py-3 text-sm">{c.product_name || '—'}</td>
                  <td className="px-4 py-3 text-sm">{c.batch_lot_number || '—'}</td>
                  <td className="px-4 py-3 text-sm max-w-xs truncate">{c.defect_summary || '—'}</td>
                  <td className="px-4 py-3"><StatusBadge status={c.workflow_status} size="sm" /></td>
                  <td className="px-4 py-3 text-sm text-gray-500">
                    {new Date(c.created_at || '').toLocaleDateString()}
                  </td>
                  <td className="px-4 py-3 text-center">
                    <a
                      href={`/complaint/${c.complaint_id}`}
                      className="text-primary-600 hover:text-primary-800 text-sm font-medium"
                    >
                      Open
                    </a>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
