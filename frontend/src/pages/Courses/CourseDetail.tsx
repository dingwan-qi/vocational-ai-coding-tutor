import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Card } from '@/components/common/Card';
import { Button } from '@/components/common/Button';
import { Breadcrumb } from '@/components/layout/Breadcrumb';
import { LoadingSpinner } from '@/components/common/LoadingSpinner';
import { ErrorState } from '@/components/common/ErrorState';
import { TaskCard } from '@/components/student/TaskCard';
import { ProgressBar } from '@/components/student/ProgressBar';
import { courseService } from '@/services/courses';
import { taskService } from '@/services/tasks';
import type { Course, Task } from '@/types/models';
import { BookOpen, Code2, FolderOpen, Clock } from 'lucide-react';
import { formatPercent, timeAgo } from '@/utils/formatters';
import { TASK_TYPE_LABELS, type TaskType } from '@/types/enums';

export default function CourseDetailPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [course, setCourse] = useState<Course | null>(null);
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    async function load() {
      if (!id) return;
      setLoading(true);
      setError('');
      try {
        const [courseData, tasksData] = await Promise.all([
          courseService.getById(id),
          taskService.list({ courseId: id, pageSize: 50 }),
        ]);
        setCourse(courseData);
        setTasks(tasksData.items || []);
      } catch (err) {
        setError(err instanceof Error ? err.message : '加载失败');
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [id]);

  if (loading) return <div className="flex justify-center py-16"><LoadingSpinner size="lg" /></div>;
  if (error) return <ErrorState message={error} onRetry={() => window.location.reload()} />;
  if (!course) return <ErrorState title="课程不存在" message="请检查链接是否正确" />;

  return (
    <div className="space-y-6">
      <Breadcrumb items={[
        { label: '课程中心', path: '/courses' },
        { label: course.name },
      ]} />

      {/* 课程头部 */}
      <Card padding="lg">
        <div className="flex flex-col sm:flex-row gap-6">
          <div className="w-full sm:w-48 h-32 bg-gradient-to-br from-navy-700 to-navy-900 rounded-xl flex items-center justify-center shrink-0">
            <BookOpen size={40} className="text-gold-400" />
          </div>
          <div className="flex-1">
            <h1 className="text-2xl font-display text-navy-800 mb-2">{course.name}</h1>
            <p className="text-sm text-navy-500 mb-4">{course.description}</p>
            <div className="flex gap-2 flex-wrap mb-4">
              {course.taskTypes.map((t: TaskType) => (
                <span key={t} className="px-3 py-1 text-xs bg-cream-200 text-navy-600 rounded-full">{TASK_TYPE_LABELS[t]}</span>
              ))}
            </div>
            <ProgressBar value={course.progress} label="学习进度" />
            <div className="flex gap-6 mt-3 text-xs text-navy-400">
              <span className="flex items-center gap-1"><Code2 size={12} /> {course.taskCount} 道任务</span>
              <span className="flex items-center gap-1"><FolderOpen size={12} /> {course.completedCount} 已完成</span>
              <span className="flex items-center gap-1"><Clock size={12} /> {timeAgo(course.createdAt)}</span>
            </div>
          </div>
        </div>
      </Card>

      {/* 任务列表 */}
      <div>
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-display text-navy-800">
            课程任务 <span className="text-sm font-normal text-navy-400">({tasks.length})</span>
          </h2>
        </div>
        <div className="space-y-3">
          {tasks.map((task) => (
            <TaskCard key={task.id} task={task} />
          ))}
          {tasks.length === 0 && (
            <Card>
              <p className="text-sm text-navy-400 text-center py-8">本课程暂无任务</p>
            </Card>
          )}
        </div>
      </div>

      {/* 资源入口 */}
      <div className="flex justify-end">
        <Button variant="outline" onClick={() => navigate('/resources')}>
          <FolderOpen size={16} />
          课程资源
        </Button>
      </div>
    </div>
  );
}
