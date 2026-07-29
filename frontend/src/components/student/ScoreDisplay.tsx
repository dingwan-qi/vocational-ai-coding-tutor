import { EvaluationStatus } from '@/types/enums';

interface ScoreDisplayProps {
  score: number;
  passedCount: number;
  totalCount: number;
  status: EvaluationStatus;
}

export function ScoreDisplay({ score, passedCount, totalCount, status }: ScoreDisplayProps) {
  const isAccepted = status === EvaluationStatus.ACCEPTED;
  const isPartial = status === EvaluationStatus.PARTIAL_ACCEPTED;
  const rate = totalCount > 0 ? (passedCount / totalCount) * 100 : 0;

  return (
    <div className="text-center py-8">
      <div className="relative inline-flex items-center justify-center w-32 h-32 mb-4">
        <svg className="w-full h-full -rotate-90" viewBox="0 0 100 100">
          <circle cx="50" cy="50" r="42" fill="none" stroke="#E8EAF0" strokeWidth="8" />
          <circle
            cx="50" cy="50" r="42" fill="none"
            stroke={isAccepted ? '#22C55E' : isPartial ? '#F59E0B' : '#EF4444'}
            strokeWidth="8"
            strokeLinecap="round"
            strokeDasharray={`${(rate / 100) * 264} 264`}
          />
        </svg>
        <span className={`absolute text-3xl font-display font-bold ${
          isAccepted ? 'text-green-600' : isPartial ? 'text-yellow-600' : 'text-red-600'
        }`}>
          {Math.round(score)}
        </span>
      </div>
      <p className="text-sm text-navy-500">
        通过 <span className="font-medium text-navy-800">{passedCount}</span> / {totalCount} 个测试用例
      </p>
    </div>
  );
}
