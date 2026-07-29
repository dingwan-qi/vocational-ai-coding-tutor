import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Card } from '@/components/common/Card';
import { Button } from '@/components/common/Button';
import { Badge } from '@/components/common/Badge';
import { Tabs } from '@/components/common/Tabs';
import { LoadingSpinner } from '@/components/common/LoadingSpinner';
import { ErrorState } from '@/components/common/ErrorState';
import { EmptyState } from '@/components/common/EmptyState';
import { KnowledgeTree } from '@/components/student/KnowledgeTree';
import { ProgressBar } from '@/components/student/ProgressBar';
import { useAuthStore } from '@/stores/authStore';
import { profileService } from '@/services/profile';
import { submissionService } from '@/services/submissions';
import type { StudentProfile, Submission } from '@/types/models';
import { EvaluationStatus, EVALUATION_STATUS_LABELS, TASK_TYPE_LABELS, type TaskType } from '@/types/enums';
import { STATUS_COLORS, TASK_TYPE_COLORS } from '@/constants';
import { formatDateTime } from '@/utils/formatters';
import { BookX, AlertTriangle, ArrowRight, Code2 } from 'lucide-react';

export default function ErrorBookPage() {
  const navigate = useNavigate();
  const user = useAuthStore((s) => s.user);
  const [profile, setProfile] = useState<StudentProfile | null>(null);
  const [errorSubmissions, setErrorSubmissions] = useState<Submission[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [tab, setTab] = useState('weakness');

  useEffect(() => {
    async function load() {
      try {
        const [prof, subs] = await Promise.all([
          profileService.getProfile(user?.id || 'stu_001'),
          submissionService.list({ studentId: user?.id || 'stu_001', pageSize: 50 }),
        ]);
        setProfile(prof);
        // 筛选错误提交
        const errors = (subs.items || []).filter(
          (s) => s.status !== EvaluationStatus.ACCEPTED && s.status !== EvaluationStatus.PENDING && s.status !== EvaluationStatus.RUNNING,
        );
        setErrorSubmissions(errors);
      } catch (err) {
        setError(err instanceof Error ? err.message : '加载失败');
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [user?.id]);

  if (loading) return <div className="flex justify-center py-16"><LoadingSpinner size="lg" /></div>;
  if (error) return <ErrorState message={error} onRetry={() => window.location.reload()} />;

  const tabs = [
    { key: 'weakness', label: '薄弱知识点', count: profile?.knowledgeMastery?.filter((k) => k.mastery < 60).length },
    { key: 'errors', label: '错题记录', count: errorSubmissions.length },
  ];

  return (
    <div className="space-y-6">
      <div className="gold-border-left">
        <h1 className="page-title">错题本</h1>
        <p className="page-subtitle">查看薄弱知识点和错题记录，针对性提升</p>
      </div>

      <Tabs tabs={tabs} activeKey={tab} onChange={setTab} />

      {tab === 'weakness' ? (
        <Card padding="lg">
          {profile?.knowledgeMastery && profile.knowledgeMastery.length > 0 ? (
            <KnowledgeTree items={profile.knowledgeMastery} />
          ) : (
            <EmptyState
              icon={<BookX size={48} strokeWidth={1.5} className="text-navy-300" />}
              title="暂无知识点记录"
              description="完成更多任务后，系统将分析你的知识点掌握情况"
            />
          )}
        </Card>
      ) : (
        <div>
          {errorSubmissions.length === 0 ? (
            <EmptyState
              icon={<AlertTriangle size={48} strokeWidth={1.5} className="text-navy-300" />}
              title="暂无错题记录"
              description="太棒了！你还没有提交过错误代码"
            />
          ) : (
            <div className="space-y-3">
              {errorSubmissions.map((sub) => {
                const colors = STATUS_COLORS[sub.status as EvaluationStatus] || STATUS_COLORS.PENDING;
                return (
                  <Card key={sub.id} hover padding="md" onClick={() => navigate(`/submissions/${sub.id}`)}>
                    <div className="flex items-start justify-between gap-3">
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center gap-2 mb-1.5">
                          <span className={`px-2 py-0.5 text-xs rounded-full ${TASK_TYPE_COLORS[sub.taskType as TaskType]}`}>
                            {TASK_TYPE_LABELS[sub.taskType as TaskType]}
                          </span>
                          <span className={`px-2 py-0.5 text-xs rounded-full ${colors.bg} ${colors.text}`}>
                            {EVALUATION_STATUS_LABELS[sub.status as EvaluationStatus]}
                          </span>
                        </div>
                        <p className="text-sm text-navy-700 mb-1">任务 #{sub.taskId}</p>
                        <p className="text-xs text-navy-400">{formatDateTime(sub.submittedAt)}</p>
                      </div>
                      <div className="flex items-center gap-2 shrink-0">
                        <ProgressBar value={sub.score} size="sm" showPercent={false} color={sub.score >= 60 ? 'gold' : 'red'} />
                        <span className={`text-sm font-medium ${sub.score >= 60 ? 'text-gold-600' : 'text-red-500'}`}>
                          {sub.score}分
                        </span>
                        <ArrowRight size={14} className="text-navy-300" />
                      </div>
                    </div>
                  </Card>
                );
              })}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
