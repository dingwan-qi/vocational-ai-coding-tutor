import { AlertTriangle } from 'lucide-react';
import { Button } from './Button';

interface ErrorStateProps {
  title?: string;
  message?: string;
  onRetry?: () => void;
}

export function ErrorState({
  title = '加载失败',
  message = '请检查网络连接后重试',
  onRetry,
}: ErrorStateProps) {
  return (
    <div className="flex flex-col items-center justify-center py-16 px-4 text-center">
      <AlertTriangle size={48} strokeWidth={1.5} className="text-red-400 mb-4" />
      <h3 className="text-lg font-display text-navy-600 mb-1">{title}</h3>
      <p className="text-sm text-navy-400 max-w-sm mb-6">{message}</p>
      {onRetry && (
        <Button variant="outline" onClick={onRetry}>
          重新加载
        </Button>
      )}
    </div>
  );
}
