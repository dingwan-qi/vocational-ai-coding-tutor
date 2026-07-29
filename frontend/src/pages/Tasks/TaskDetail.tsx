import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Card } from '@/components/common/Card';
import { Button } from '@/components/common/Button';
import { Badge } from '@/components/common/Badge';
import { Breadcrumb } from '@/components/layout/Breadcrumb';
import { LoadingSpinner } from '@/components/common/LoadingSpinner';
import { ErrorState } from '@/components/common/ErrorState';
import { taskService } from '@/services/tasks';
import type { Task } from '@/types/models';
import { TASK_TYPE_LABELS, DIFFICULTY_LABELS, LANGUAGE_LABELS, type TaskType, type Difficulty, type Language } from '@/types/enums';
import { TASK_TYPE_COLORS, DIFFICULTY_COLORS } from '@/constants';
import { Code2, Clock, Cpu, FileText, ArrowRight } from 'lucide-react';
import { formatDuration } from '@/utils/formatters';

export default function TaskDetailPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [task, setTask] = useState<Task | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    async function load() {
      if (!id) return;
      setLoading(true);
      setError('');
      try {
        const data = await taskService.getById(id);
        setTask(data);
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
  if (!task) return <ErrorState title="任务不存在" message="请检查链接是否正确" />;

  return (
    <div className="space-y-6">
      <Breadcrumb items={[
        { label: '任务列表', path: '/tasks' },
        { label: task.title },
      ]} />

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* 题目详情 - 左侧 */}
        <div className="lg:col-span-2 space-y-6">
          <Card padding="lg">
            <div className="flex items-center gap-3 mb-4">
              <span className={`px-3 py-1 text-xs rounded-full font-medium ${TASK_TYPE_COLORS[task.taskType as TaskType]}`}>
                {TASK_TYPE_LABELS[task.taskType as TaskType]}
              </span>
              <span className={`px-3 py-1 text-xs rounded-full font-medium ${DIFFICULTY_COLORS[task.difficulty as Difficulty]}`}>
                {DIFFICULTY_LABELS[task.difficulty as Difficulty]}
              </span>
              <Badge variant="default" size="sm">{LANGUAGE_LABELS[task.language as Language]}</Badge>
            </div>

            <h1 className="text-2xl font-display text-navy-800 mb-4">{task.title}</h1>
            <div className="prose prose-sm max-w-none text-navy-600 whitespace-pre-wrap leading-relaxed">
              {task.description}
            </div>

            {/* 代码模板 */}
            {task.template && (
              <div className="mt-4 p-4 bg-navy-800 rounded-lg overflow-x-auto">
                <pre className="text-cream-100 text-sm font-mono">{task.template}</pre>
              </div>
            )}
          </Card>

          {/* 测试用例 */}
          {task.testCases && task.testCases.length > 0 && (
            <Card padding="lg">
              <h2 className="font-display text-navy-800 mb-4">测试用例</h2>
              <div className="space-y-3">
                {task.testCases.filter((tc) => !tc.isHidden).map((tc, idx) => (
                  <div key={tc.caseId || tc.id} className="p-3 bg-cream-100 rounded-lg">
                    <div className="text-xs text-navy-400 mb-1">用例 #{idx + 1} {tc.score !== undefined && <span className="ml-2 text-gold-600">({tc.score}分)</span>}</div>
                    <div className="text-sm">
                      <span className="text-navy-400">输入：</span>
                      <code className="text-navy-700">{tc.input || '(无)'}</code>
                    </div>
                    <div className="text-sm mt-1">
                      <span className="text-navy-400">预期输出：</span>
                      <code className="text-navy-700">{tc.expectedOutput}</code>
                    </div>
                  </div>
                ))}
              </div>
            </Card>
          )}
        </div>

        {/* 侧边信息 - 右侧 */}
        <div className="space-y-4">
          <Card padding="md">
            <h3 className="font-display text-navy-800 mb-4">任务信息</h3>
            <div className="space-y-3 text-sm">
              <div className="flex items-center gap-2 text-navy-600">
                <Code2 size={16} />
                <span>语言：{LANGUAGE_LABELS[task.language as Language]}</span>
              </div>
              <div className="flex items-center gap-2 text-navy-600">
                <Clock size={16} />
                <span>时间限制：{formatDuration(task.timeLimit)}</span>
              </div>
              <div className="flex items-center gap-2 text-navy-600">
                <Cpu size={16} />
                <span>内存限制：{task.memoryLimit} MB</span>
              </div>
              <div className="flex items-center gap-2 text-navy-600">
                <FileText size={16} />
                <span>测试用例：{task.testCaseCount} 个</span>
              </div>
            </div>
          </Card>

          {/* 知识点 */}
          <Card padding="md">
            <h3 className="font-display text-navy-800 mb-3">相关知识点</h3>
            <div className="flex gap-1.5 flex-wrap">
              {task.knowledgePoints.map((kp) => (
                <span key={kp.knowledgePointId} className="px-2.5 py-1 text-xs bg-cream-200 text-navy-600 rounded-full">
                  {kp.knowledgePointName}
                </span>
              ))}
            </div>
          </Card>

          <Button className="w-full" size="lg" onClick={() => navigate(`/editor/${task.id}`)}>
            <Code2 size={18} />
            开始编程
            <ArrowRight size={16} />
          </Button>
        </div>
      </div>
    </div>
  );
}
