import { useState } from 'react';
import type { ComplaintDetail } from '../types/complaint';

interface ComplaintFormProps {
  complaint: ComplaintDetail | null;
  onFieldChange?: (field: string, value: string) => void;
  readonly?: boolean;
}

// Fields shown on the complaint form (matches backend model columns)
const formFields = [
  { key: 'product_name', label: 'Product Name', required: true },
  { key: 'product_strength_grade', label: 'Strength/Grade' },
  { key: 'batch_lot_number', label: 'Batch/Lot Number', required: true },
  { key: 'manufacturing_date', label: 'Manufacturing Date' },
  { key: 'expiry_date', label: 'Expiry Date' },
  { key: 'affected_quantity', label: 'Affected Quantity' },
  { key: 'issue_category', label: 'Issue Category' },
  { key: 'defect_summary', label: 'Defect Summary', type: 'textarea', required: true },
  { key: 'complaint_source', label: 'Complaint Source' },
  { key: 'customer_name', label: 'Customer Name' },
];

export default function ComplaintForm({ complaint, onFieldChange, readonly = false }: ComplaintFormProps) {
  const getField = (key: string): string => {
    if (complaint) return (complaint as any)[key] ?? '';
    return '';
  };

  const handleFieldChange = (key: string, value: string) => {
    onFieldChange?.(key, value);
  };

  if (!complaint) {
    return (
      <div className="card">
        <h3 className="text-lg font-semibold mb-4">Complaint Form</h3>
        <p className="text-gray-500 text-sm">No complaint loaded. Create or select a complaint to begin.</p>
      </div>
    );
  }

  return (
    <div className="card">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold">Complaint #{complaint.complaint_number}</h3>
        {!readonly && <span className="text-xs text-gray-500">Editable — your changes are saved automatically</span>}
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {formFields.map((f) => (
          <div key={f.key} className={f.type === 'textarea' ? 'md:col-span-2' : ''}>
            <label className="block text-xs font-medium text-gray-700 mb-1">
              {f.label}{f.required && <span className="text-red-500">*</span>}
            </label>
            {f.type === 'textarea' ? (
              <textarea
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-200 focus:border-primary-500"
                value={getField(f.key)}
                onChange={(e) => handleFieldChange(f.key, e.target.value)}
                rows={3}
                readOnly={readonly}
              />
            ) : (
              <input
                type="text"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-200 focus:border-primary-500"
                value={getField(f.key)}
                onChange={(e) => handleFieldChange(f.key, e.target.value)}
                readOnly={readonly}
              />
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
