import type { WorkflowStatus } from '../types/complaint';

interface StatusBadgeProps {
  status: WorkflowStatus;
  size?: 'sm' | 'md';
}

const statusConfig: Record<WorkflowStatus, { label: string; className: string }> = {
  draft: { label: 'Draft', className: 'bg-gray-100 text-gray-700' },
  pending_triage: { label: 'Pending Triage', className: 'bg-amber-100 text-amber-800' },
  under_review: { label: 'Under Review', className: 'bg-blue-100 text-blue-800' },
  ready_to_commit: { label: 'Ready to Commit', className: 'bg-purple-100 text-purple-800' },
  saved: { label: 'Saved', className: 'bg-green-100 text-green-800' },
};

export default function StatusBadge({ status, size = 'md' }: StatusBadgeProps) {
  const config = statusConfig[status] || statusConfig.draft;
  const sizeClass = size === 'sm' ? 'px-2 py-0.5 text-xs' : 'px-3 py-1 text-sm';

  return (
    <span className={`inline-flex items-center rounded-full font-medium ${sizeClass} ${config.className}`}>
      {config.label}
    </span>
  );
}
