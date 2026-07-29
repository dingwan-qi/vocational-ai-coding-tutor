import { HintLevel } from '@/types/enums';
import { HINT_LEVEL_INFO } from '@/constants';
import { Lightbulb, BookOpen, AlertCircle, Wrench, Code2 } from 'lucide-react';

interface HintCardProps {
  hint: string;
  hintLevel: HintLevel;
  question?: string;
  knowledgePoints?: { knowledgePointId: string; knowledgePointName: string }[];
  onRequestMore?: () => void;
}

const hintIcons: Record<HintLevel, React.ReactNode> = {
  [HintLevel.DIRECTION]: <Lightbulb size={18} className="text-yellow-500" />,
  [HintLevel.KNOWLEDGE]: <BookOpen size={18} className="text-blue-500" />,
  [HintLevel.ERROR_POSITION]: <AlertCircle size={18} className="text-red-500" />,
  [HintLevel.LOCAL_SUGGESTION]: <Wrench size={18} className="text-emerald-500" />,
  [HintLevel.REFERENCE]: <Code2 size={18} className="text-purple-500" />,
};

const hintBorders: Record<HintLevel, string> = {
  [HintLevel.DIRECTION]: 'border-l-yellow-400 bg-yellow-50/50',
  [HintLevel.KNOWLEDGE]: 'border-l-blue-400 bg-blue-50/50',
  [HintLevel.ERROR_POSITION]: 'border-l-red-400 bg-red-50/50',
  [HintLevel.LOCAL_SUGGESTION]: 'border-l-emerald-400 bg-emerald-50/50',
  [HintLevel.REFERENCE]: 'border-l-purple-400 bg-purple-50/50',
};

export function HintCard({ hint, hintLevel, question, knowledgePoints, onRequestMore }: HintCardProps) {
  const info = HINT_LEVEL_INFO[hintLevel];

  return (
    <div className={`border-l-4 rounded-r-lg p-4 mb-3 ${hintBorders[hintLevel]}`}>
      <div className="flex items-center gap-2 mb-2">
        {hintIcons[hintLevel]}
        <span className="text-xs font-medium text-navy-500">
          {info.label} · {info.description}
        </span>
      </div>

      {question && (
        <p className="text-sm text-navy-700 font-medium mb-2">提示问题：{question}</p>
      )}

      {hint && <p className="text-sm text-navy-600 leading-relaxed mb-2">{hint}</p>}

      {knowledgePoints && knowledgePoints.length > 0 && (
        <div className="flex gap-1.5 flex-wrap mt-3">
          {knowledgePoints.map((kp) => (
            <span key={kp.knowledgePointId} className="px-2 py-0.5 text-xs bg-navy-100 text-navy-600 rounded-full">
              {kp.knowledgePointName}
            </span>
          ))}
        </div>
      )}

      {onRequestMore && hintLevel < HintLevel.REFERENCE && (
        <button
          onClick={onRequestMore}
          className="mt-3 text-xs text-gold-600 hover:text-gold-700 font-medium"
        >
          需要更多提示 →
        </button>
      )}
    </div>
  );
}
