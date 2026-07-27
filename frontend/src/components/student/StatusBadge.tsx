import { EvaluationStatus, EVALUATION_STATUS_LABELS } from '@/types/enums';
import { STATUS_COLORS } from '@/constants';
import { Loader2 } from 'lucide-react';

interface StatusBadgeProps {
  status: EvaluationStatus;
}

export function StatusBadge({ status }: StatusBadgeProps) {
  const colors = STATUS_COLORS[status] || STATUS_COLORS.PENDING;
  const label = EVALUATION_STATUS_LABELS[status] || status;

  return (
    <span className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium ${colors.bg} ${colors.text}`}>
      {status === EvaluationStatus.RUNNING && <Loader2 size={12} className="animate-spin" />}
      {label}
    </span>
  );
}
