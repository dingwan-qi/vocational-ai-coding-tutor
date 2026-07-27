import { useEffect, useState } from 'react';
import { Card } from '@/components/common/Card';
import { Input } from '@/components/common/Input';
import { Select } from '@/components/common/Select';
import { LoadingSpinner } from '@/components/common/LoadingSpinner';
import { EmptyState } from '@/components/common/EmptyState';
import { ErrorState } from '@/components/common/ErrorState';
import { Pagination } from '@/components/common/Pagination';
import { TaskCard } from '@/components/student/TaskCard';
import { taskService } from '@/services/tasks';
import type { Task } from '@/types/models';
import { TASK_TYPE_LABELS, DIFFICULTY_LABELS, LANGUAGE_LABELS, TaskType, Difficulty, Language } from '@/types/enums';
import { Search } from 'lucide-react';

export default function TaskListPage() {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [keyword, setKeyword] = useState('');
  const [taskType, setTaskType] = useState('');
  const [difficulty, setDifficulty] = useState('');
  const [language, setLanguage] = useState('');

  const TYPE_OPTIONS = [{ value: '', label: '全部类型' }, ...Object.values(TaskType).map((t) => ({ value: t, label: TASK_TYPE_LABELS[t] }))];
  const DIFFICULTY_OPTIONS = [{ value: '', label: '全部难度' }, ...Object.values(Difficulty).map((d) => ({ value: d, label: DIFFICULTY_LABELS[d] }))];
  const LANGUAGE_OPTIONS = [{ value: '', label: '全部语言' }, ...Object.values(Language).map((l) => ({ value: l, label: LANGUAGE_LABELS[l] }))];

  async function loadTasks(p: number = page) {
    setLoading(true);
    setError('');
    try {
      const params: Record<string, unknown> = { page: p, pageSize: 10 };
      if (keyword) params.keyword = keyword;
      if (taskType) params.taskType = taskType;
      if (difficulty) params.difficulty = difficulty;
      if (language) params.language = language;
      const data = await taskService.list(params);
      setTasks(data.items || []);
      setTotal(data.total || 0);
    } catch (err) {
      setError(err instanceof Error ? err.message : '加载失败');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { loadTasks(1); setPage(1); }, [taskType, difficulty, language]);

  function handleSearch() { loadTasks(1); setPage(1); }

  return (
    <div className="space-y-6">
      <div className="gold-border-left">
        <h1 className="page-title">任务列表</h1>
        <p className="page-subtitle">选择编程任务，开始练习与提交</p>
      </div>

      {/* 筛选栏 */}
      <Card padding="md">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
          <div className="relative">
            <Input placeholder="搜索任务..." value={keyword}
              onChange={(e) => setKeyword(e.target.value)}
              onKeyDown={(e) => { if (e.key === 'Enter') handleSearch(); }} />
            <button onClick={handleSearch} className="absolute right-2 top-1/2 -translate-y-1/2 p-1.5 text-navy-400 hover:text-navy-600">
              <Search size={16} />
            </button>
          </div>
          <Select options={TYPE_OPTIONS} value={taskType} onChange={(e) => setTaskType(e.target.value)} />
          <Select options={DIFFICULTY_OPTIONS} value={difficulty} onChange={(e) => setDifficulty(e.target.value)} />
          <Select options={LANGUAGE_OPTIONS} value={language} onChange={(e) => setLanguage(e.target.value)} />
        </div>
      </Card>

      {/* 任务列表 */}
      {loading ? (
        <div className="flex justify-center py-16"><LoadingSpinner size="lg" /></div>
      ) : error ? (
        <ErrorState message={error} onRetry={() => loadTasks()} />
      ) : tasks.length === 0 ? (
        <EmptyState title="暂无任务" description="试试更改筛选条件" />
      ) : (
        <>
          <div className="space-y-3">
            {tasks.map((task) => <TaskCard key={task.id} task={task} />)}
          </div>
          <Pagination current={page} total={total} pageSize={10} onChange={(p) => { setPage(p); loadTasks(p); }} />
        </>
      )}
    </div>
  );
}
