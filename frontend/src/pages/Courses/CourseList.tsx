import { useEffect, useState } from 'react';
import { Card } from '@/components/common/Card';
import { Input } from '@/components/common/Input';
import { Select } from '@/components/common/Select';
import { LoadingSpinner } from '@/components/common/LoadingSpinner';
import { EmptyState } from '@/components/common/EmptyState';
import { ErrorState } from '@/components/common/ErrorState';
import { CourseCard } from '@/components/student/CourseCard';
import { courseService } from '@/services/courses';
import type { Course } from '@/types/models';
import { TASK_TYPE_LABELS, TaskType } from '@/types/enums';
import { Search } from 'lucide-react';

const TYPE_OPTIONS = [
  { value: '', label: '全部类型' },
  ...Object.values(TaskType).map((t) => ({ value: t, label: TASK_TYPE_LABELS[t] })),
];

export default function CourseListPage() {
  const [courses, setCourses] = useState<Course[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [keyword, setKeyword] = useState('');
  const [taskType, setTaskType] = useState('');

  async function loadCourses() {
    setLoading(true);
    setError('');
    try {
      const params: Record<string, unknown> = { pageSize: 50 };
      if (keyword) params.keyword = keyword;
      if (taskType) params.taskType = taskType;
      const data = await courseService.list(params);
      setCourses(data.items || []);
    } catch (err) {
      setError(err instanceof Error ? err.message : '加载失败');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadCourses();
  }, [taskType]);

  function handleSearch() {
    loadCourses();
  }

  return (
    <div className="space-y-6">
      <div className="gold-border-left">
        <h1 className="page-title">课程中心</h1>
        <p className="page-subtitle">浏览所有课程，选择你感兴趣的方向</p>
      </div>

      {/* 筛选栏 */}
      <Card padding="md">
        <div className="flex flex-col sm:flex-row gap-3">
          <div className="flex-1 relative">
            <Input
              placeholder="搜索课程..."
              value={keyword}
              onChange={(e) => setKeyword(e.target.value)}
              onKeyDown={(e) => { if (e.key === 'Enter') handleSearch(); }}
            />
            <button
              onClick={handleSearch}
              className="absolute right-2 top-1/2 -translate-y-1/2 p-1.5 text-navy-400 hover:text-navy-600"
            >
              <Search size={16} />
            </button>
          </div>
          <Select
            options={TYPE_OPTIONS}
            value={taskType}
            onChange={(e) => setTaskType(e.target.value)}
            className="sm:w-40"
          />
        </div>
      </Card>

      {/* 课程列表 */}
      {loading ? (
        <div className="flex justify-center py-16"><LoadingSpinner size="lg" /></div>
      ) : error ? (
        <ErrorState message={error} onRetry={loadCourses} />
      ) : courses.length === 0 ? (
        <EmptyState title="暂无课程" description="当前没有可用的课程" />
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {courses.map((course) => (
            <CourseCard key={course.id} course={course} />
          ))}
        </div>
      )}
    </div>
  );
}
