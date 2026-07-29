import { FileX } from 'lucide-react';

interface EmptyStateProps {
  icon?: React.ReactNode;
  title?: string;
  description?: string;
  action?: React.ReactNode;
}

export function EmptyState({
  icon,
  title = '暂无数据',
  description,
  action,
}: EmptyStateProps) {
  return (
    <div className="flex flex-col items-center justify-center py-16 px-4 text-center">
      <div className="text-navy-300 mb-4">
        {icon || <FileX size={48} strokeWidth={1.5} />}
      </div>
      <h3 className="text-lg font-display text-navy-600 mb-1">{title}</h3>
      {description && <p className="text-sm text-navy-400 max-w-sm mb-6">{description}</p>}
      {action}
    </div>
  );
}
