import { useEffect, useState, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useAppDispatch, useAppSelector } from '../hooks/useAppDispatch';
import apiClient from '../api/client';
import type { ComplaintDetail, RiskOut } from '../types/complaint';
import ComplaintForm from '../components/ComplaintForm';
import AICopilot from '../components/AICopilot';
import RiskCard from '../components/RiskCard';
import SummaryCard from '../components/SummaryCard';
import UploadComponent from '../components/UploadComponent';
import StatusBadge from '../components/StatusBadge';
import Loading from '../components/Loading';
import { addToast } from '../store/slices/uiSlice';
import { setCurrentComplaint } from '../store/slices/complaintSlice';

export default function CustomerComplaint() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [complaint, setComplaint] = useState<ComplaintDetail | null>(null);
  const [loading, setLoading] = useState(false);
  const [activeTab, setActiveTab] = useState<'form' | 'copilot'>('form');
  const [extractionMessage, setExtractionMessage] = useState<string | null>(null);
  const [riskData, setRiskData] = useState<RiskOut | null>(null);
  const dispatch = useAppDispatch();

  // Ensure the complaint form stays editable and reflects latest data
  const handleFieldChange = (field: string, value: string) => {
    if (!complaint) return;
    setComplaint({ ...complaint, [field]: value });
  };

  const loadComplaint = useCallback(async () => {
    if (!id) return;
    setLoading(true);
    try {
      const resp = await apiClient.get<ComplaintDetail>(`/api/complaints/${id}`);
      setComplaint(resp.data);
    } catch (err: any) {
      console.error(err);
      dispatch(addToast({ type: 'error', title: 'Error', message: 'Failed to load complaint' }));
    } finally {
      setLoading(false);
    }
  }, [id, dispatch]);

  useEffect(() => {
    loadComplaint();
  }, [loadComplaint]);

  const handleExtract = async () => {
    if (!id) return;
    setLoading(true);
    try {
      const resp = await apiClient.post<{success: boolean; data: any; complaint_id: string; complaint_number: string; workflow_status: string}>(`/api/complaints/${id}/extract`, {});
      console.log('[DEBUG] Extraction response:', resp.data);

      if (resp.data.success && resp.data.data) {
        // Update local complaint state with extracted data
        setComplaint(prev => {
          if (!prev) return prev;
          return {
            ...prev,
            ...resp.data.data,
            complaint_id: resp.data.complaint_id,
            complaint_number: resp.data.complaint_number,
            workflow_status: resp.data.workflow_status,
          };
        });

        // Dispatch to Redux to update global state
        dispatch(setCurrentComplaint({
          ...complaint,
          ...resp.data.data,
          complaint_id: resp.data.complaint_id,
          complaint_number: resp.data.complaint_number,
          workflow_status: resp.data.workflow_status,
        }));

        setExtractionMessage('✅ Complaint extracted successfully. The complaint form has been populated.');
        dispatch(addToast({ type: 'success', title: 'Success', message: 'AI extraction completed' }));
      } else {
        throw new Error('Extraction returned unsuccessful response');
      }
    } catch (err: any) {
      console.error('[DEBUG] Extraction error:', err?.response?.data || err.message);
      const errorMsg = err?.response?.data?.detail || 'Extraction failed';
      dispatch(addToast({ type: 'error', title: 'Error', message: errorMsg }));
    } finally {
      setLoading(false);
    }
  };

  const handleRisk = async () => {
    if (!id) return;
    setLoading(true);
    try {
      // Pass current complaint fields so risk uses the extracted data shown in the UI
      const resp = await apiClient.post<RiskOut>(`/api/complaints/${id}/risk`, {
        product_name: complaint?.product_name,
        product_strength_grade: complaint?.product_strength_grade,
        batch_lot_number: complaint?.batch_lot_number,
        affected_quantity: complaint?.affected_quantity,
        defect_summary: complaint?.defect_summary,
        issue_category: complaint?.issue_category,
      });
      console.log('[DEBUG] Risk response:', resp.data);
      setRiskData(resp.data);
      dispatch(addToast({ type: 'success', title: 'Success', message: 'Risk assessment updated' }));
    } catch {
      dispatch(addToast({ type: 'error', title: 'Error', message: 'Risk assessment failed' }));
    } finally {
      setLoading(false);
    }
  };

  const handleSummary = async () => {
    if (!id) return;
    setLoading(true);
    try {
      // Pass current complaint state so summary uses the extracted fields
      const resp = await apiClient.post(`/api/complaints/${id}/summary`, {
        product_name: complaint?.product_name,
        product_strength_grade: complaint?.product_strength_grade,
        batch_lot_number: complaint?.batch_lot_number,
        affected_quantity: complaint?.affected_quantity,
        defect_summary: complaint?.defect_summary,
        issue_category: complaint?.issue_category,
        customer_name: complaint?.customer_name,
      });
      console.log('[DEBUG] Summary response:', resp.data);
      await loadComplaint();
    } catch {
      dispatch(addToast({ type: 'error', title: 'Error', message: 'Summary generation failed' }));
    } finally {
      setLoading(false);
    }
  };

  const handleCapa = async () => {
    if (!id) return;
    setLoading(true);
    try {
      await apiClient.post(`/api/complaints/${id}/capa`);
      await loadComplaint();
      dispatch(addToast({ type: 'success', title: 'Success', message: 'CAPA recommendations generated' }));
    } catch {
      dispatch(addToast({ type: 'error', title: 'Error', message: 'CAPA generation failed' }));
    } finally {
      setLoading(false);
    }
  };

  const handleRootCause = async () => {
    if (!id) return;
    setLoading(true);
    try {
      await apiClient.post(`/api/complaints/${id}/root-cause`);
      await loadComplaint();
    } catch {
      dispatch(addToast({ type: 'error', title: 'Error', message: 'Root cause failed' }));
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async () => {
    if (!id) return;
    setLoading(true);
    try {
      await apiClient.post(`/api/complaints/${id}/save`);
      await loadComplaint();
      dispatch(addToast({ type: 'success', title: 'Saved', message: 'Complaint saved to PostgreSQL' }));
    } catch (err: any) {
      dispatch(addToast({ type: 'error', title: 'Error', message: err?.response?.data?.detail || 'Save failed' }));
    } finally {
      setLoading(false);
    }
  };

  const handleUploadComplete = (result: any) => {
    if (result?.complaint_id) {
      navigate(`/complaint/${result.complaint_id}`);
    }
  };

  if (!id) {
    return <div className="card">Invalid complaint ID.</div>;
  }

  if (loading && !complaint) {
    return <Loading label="Loading complaint..." />;
  }

  return (
    <div className="space-y-6">
      {/* Header — tabs for Form vs Copilot */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-4">
          <h1 className="text-2xl font-bold text-gray-900">
            {complaint?.complaint_number || 'Complaint'}
          </h1>
          {complaint && <StatusBadge status={complaint.workflow_status} />}
        </div>
        <div className="flex gap-2">
          {['form', 'copilot'].map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab as any)}
              className={`btn text-sm ${
                activeTab === tab ? 'btn-primary' : 'btn-outline'
              }`}
            >
              {tab === 'form' ? '📋 Form' : '🤖 AI Copilot'}
            </button>
          ))}
        </div>
      </div>

      {/* Two-column layout: Form on left, AI Copilot on right */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left column — Complaint Form (always visible) */}
        <div className="lg:col-span-2 space-y-4">
          <ComplaintForm
            complaint={complaint}
            onFieldChange={handleFieldChange}
            readonly={complaint?.workflow_status === 'saved'}
          />

          <div className="flex gap-2">
            <button onClick={handleExtract} disabled={loading} className="btn btn-primary">
              {loading ? 'Running...' : 'Run AI Extraction'}
            </button>
            <button onClick={handleRisk} disabled={loading} className="btn btn-outline">
              Risk Assessment
            </button>
            <button onClick={handleSummary} disabled={loading} className="btn btn-outline">
              Generate Summary
            </button>
            <button onClick={handleCapa} disabled={loading} className="btn btn-outline">
              CAPA Recommendations
            </button>
            <button onClick={handleRootCause} disabled={loading} className="btn btn-outline">
              Root Cause
            </button>
            {complaint?.workflow_status !== 'saved' && (
              <button onClick={handleSave} disabled={loading} className="btn btn-primary">
                Save to DB
              </button>
            )}
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <SummaryCard
              summary={complaint?.ai_summary ? { narrative: complaint.ai_summary, key_facts: {}, confidence: 0.9 } : null}
              onGenerate={handleSummary}
              loading={loading}
            />
            {complaint?.capa_recommendations && (
              <CapaDisplay capa={complaint.capa_recommendations} />
            )}
            {complaint?.root_cause_analysis && (
              <RootCauseDisplay rc={complaint.root_cause_analysis} />
            )}
          </div>

          {complaint?.duplicate_info && (
            <DuplicateDisplay dupInfo={complaint.duplicate_info} />
          )}
        </div>

        {/* Right column — AI Copilot and Risk */}
        <div className="space-y-4">
          <AICopilot
            complaint={complaint}
            onCorrectionsApplied={(corrections) => {
              // Update ONLY the corrected fields in the form
              if (corrections && corrections.length > 0) {
                setComplaint(prev => {
                  if (!prev) return prev;
                  const updated = { ...prev };
                  corrections.forEach((c: any) => {
                    if (c.field && c.new_value !== undefined) {
                      (updated as any)[c.field] = c.new_value;
                    }
                  });
                  return updated;
                });
              }
              if (id) loadComplaint();
            }}
            extractionMessage={extractionMessage}
            initialText={complaint?.raw_input_text}
          />
          <RiskCard
            risk={riskData}
            onAssess={handleRisk}
            loading={loading}
          />
          <UploadComponent onUploadComplete={handleUploadComplete} />
        </div>
      </div>
    </div>
  );
}

function CapaDisplay({ capa }: { capa: Record<string, any> }) {
  return (
    <div className="card">
      <h3 className="text-lg font-semibold mb-3">CAPA Recommendations</h3>
      {(['containment', 'corrective', 'preventive'] as const).map((cat) => (
        <div key={cat} className="mb-3">
          <span className="text-xs font-medium text-gray-600 uppercase">{cat}</span>
          {(capa[cat] || []).map((item: { action: string; justification: string }, i: number) => (
            <div key={i} className="mt-1 text-sm">
              <span className="font-medium">• {item.action}</span>
              <p className="text-xs text-gray-500 ml-4">{item.justification}</p>
            </div>
          ))}
        </div>
      ))}
    </div>
  );
}

function RootCauseDisplay({ rc }: { rc: Record<string, any> }) {
  return (
    <div className="card">
      <h3 className="text-lg font-semibold mb-2">Root Cause Analysis</h3>
      <p className="text-sm text-gray-700 mb-2">{rc.root_cause}</p>
      {rc.contributing_factors && (
        <ul className="text-xs text-gray-600 list-disc list-inside">
          {rc.contributing_factors.map((f: string, i: number) => <li key={i}>{f}</li>)}
        </ul>
      )}
    </div>
  );
}

function DuplicateDisplay({ dupInfo }: { dupInfo: Record<string, any> }) {
  const hasDup = dupInfo.has_likely_duplicate;
  if (!hasDup) return null;

  return (
    <div className="card border-amber-200 bg-amber-50">
      <h3 className="text-lg font-semibold text-amber-800 mb-2">⚠ Potential Duplicate Detected</h3>
      {(dupInfo.top_candidates || []).map((c: any, i: number) => (
        <div key={i} className="text-sm text-amber-800">
          • {c.matched_complaint_number}: {c.reason} (score: {(c.similarity_score * 100).toFixed(0)}%)
        </div>
      ))}
    </div>
  );
}
