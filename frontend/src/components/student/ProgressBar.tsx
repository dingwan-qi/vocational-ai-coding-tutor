interface ProgressBarProps {
  value: number; // 0-100
  label?: string;
  showPercent?: boolean;
  size?: 'sm' | 'md';
  color?: 'gold' | 'navy' | 'green' | 'red' | 'blue';
}

const colors = {
  gold: 'bg-gold-500',
  navy: 'bg-navy-800',
  green: 'bg-green-500',
  red: 'bg-red-500',
  blue: 'bg-blue-500',
};

export function ProgressBar({ value, label, showPercent = true, size = 'md', color = 'gold' }: ProgressBarProps) {
  const clampedValue = Math.max(0, Math.min(100, value));
  const height = size === 'sm' ? 'h-1.5' : 'h-2.5';

  return (
    <div className="w-full">
      {(label || showPercent) && (
        <div className="flex justify-between items-center mb-1.5">
          {label && <span className="text-sm text-navy-600">{label}</span>}
          {showPercent && <span className="text-sm font-medium text-navy-700">{Math.round(clampedValue)}%</span>}
        </div>
      )}
      <div className={`w-full bg-navy-100 rounded-full ${height}`}>
        <div
          className={`${height} rounded-full transition-all duration-500 ${colors[color]}`}
          style={{ width: `${clampedValue}%` }}
        />
      </div>
    </div>
  );
}
