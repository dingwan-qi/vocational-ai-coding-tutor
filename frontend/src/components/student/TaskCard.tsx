import { useNavigate } from 'react-router-dom';
import type { Task } from '@/types/models';
import { Card } from '@/components/common/Card';
import { Badge } from '@/components/common/Badge';
import {
  TASK_TYPE_COLORS, DIFFICULTY_COLORS,
} from '@/constants';
import { TASK_TYPE_LABELS, DIFFICULTY_LABELS, type TaskType, type Difficulty } from '@/types/enums';
import { ChevronRight } from 'lucide-react';

interface TaskCardProps {
  task: Task;
  statusLabel?: string;
}

export function TaskCard({ task, statusLabel }: TaskCardProps) {
  const navigate = useNavigate();

  return (
    <Card hover padding="md" onClick={() => navigate(`/tasks/${task.id}`)}>
      <div className="flex items-start justify-between gap-3">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-2">
            <span className={`px-2 py-0.5 text-xs rounded-full font-medium ${TASK_TYPE_COLORS[task.taskType as TaskType]}`}>
              {TASK_TYPE_LABELS[task.taskType as TaskType]}
            </span>
            <span className={`px-2 py-0.5 text-xs rounded-full font-medium ${DIFFICULTY_COLORS[task.difficulty as Difficulty]}`}>
              {DIFFICULTY_LABELS[task.difficulty as Difficulty]}
            </span>
            {statusLabel && (
              <Badge variant="success" size="sm">{statusLabel}</Badge>
            )}
          </div>
          <h3 className="font-display text-navy-800 text-lg mb-1.5 truncate">{task.title}</h3>
          <p className="text-sm text-navy-500 line-clamp-2 mb-3">{task.description}</p>
          <div className="flex gap-1.5 flex-wrap">
            {task.knowledgePoints.map((kp) => (
              <span key={kp.knowledgePointId} className="px-2 py-0.5 text-xs bg-cream-200 text-navy-600 rounded-full">
                {kp.knowledgePointName}
              </span>
            ))}
          </div>
        </div>
        <ChevronRight size={20} className="text-navy-300 shrink-0 mt-1" />
      </div>
    </Card>
  );
}
