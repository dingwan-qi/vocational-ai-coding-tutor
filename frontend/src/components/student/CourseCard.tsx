import { useNavigate } from 'react-router-dom';
import type { Course } from '@/types/models';
import { Card } from '@/components/common/Card';
import { Badge } from '@/components/common/Badge';
import { TASK_TYPE_LABELS, type TaskType } from '@/types/enums';
import { BookOpen, BarChart3 } from 'lucide-react';
import { formatPercent } from '@/utils/formatters';

interface CourseCardProps {
  course: Course;
}

export function CourseCard({ course }: CourseCardProps) {
  const navigate = useNavigate();

  return (
    <Card hover padding="none" onClick={() => navigate(`/courses/${course.id}`)}>
      <div className="h-36 bg-gradient-to-br from-navy-700 to-navy-900 relative overflow-hidden">
        <div className="absolute inset-0 opacity-20">
          <div className="absolute -right-8 -top-8 w-32 h-32 bg-gold-500 rounded-full blur-2xl" />
        </div>
        <div className="relative p-5 h-full flex flex-col justify-end">
          <h3 className="text-xl font-display text-white mb-2">{course.name}</h3>
          <div className="flex gap-1.5 flex-wrap">
            {course.taskTypes.map((type: TaskType) => (
              <span key={type} className="px-2 py-0.5 text-xs bg-white/20 text-white rounded-full">
                {TASK_TYPE_LABELS[type]}
              </span>
            ))}
          </div>
        </div>
      </div>
      <div className="p-5">
        <p className="text-sm text-navy-500 line-clamp-2 mb-4">{course.description}</p>
        <div className="flex items-center justify-between text-sm">
          <div className="flex items-center gap-1 text-navy-500">
            <BookOpen size={14} />
            <span>{course.taskCount} 道任务</span>
          </div>
          <div className="flex items-center gap-1 text-gold-600">
            <BarChart3 size={14} />
            <span>完成 {formatPercent(course.progress)}</span>
          </div>
        </div>
        <div className="mt-3 w-full bg-navy-100 rounded-full h-1.5">
          <div
            className="bg-gold-500 h-full rounded-full transition-all"
            style={{ width: `${course.progress}%` }}
          />
        </div>
      </div>
    </Card>
  );
}
