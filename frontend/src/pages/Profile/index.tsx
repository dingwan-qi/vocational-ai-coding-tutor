import { useEffect, useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Card } from '@/components/common/Card';
import { Button } from '@/components/common/Button';
import { Badge } from '@/components/common/Badge';
import { LoadingSpinner } from '@/components/common/LoadingSpinner';
import { ErrorState } from '@/components/common/ErrorState';
import { SkillRadarChart } from '@/components/student/SkillRadarChart';
import { ProgressBar } from '@/components/student/ProgressBar';
import { KnowledgeTree } from '@/components/student/KnowledgeTree';
import { useAuthStore } from '@/stores/authStore';
import { profileService } from '@/services/profile';
import { recommendationService } from '@/services/recommendations';
import type { StudentProfile, RecommendedTask } from '@/types/models';
import { formatPercent } from '@/utils/formatters';
import { TrendingUp, Target, BookOpen, Code2, ArrowRight, Award, Star, Clock } from 'lucide-react';

const LEVEL_LABELS: Record<string, string> = {
  beginner: '初学者',
  intermediate: '进阶中',
  advanced: '高阶水平',
};

const TASK_TYPE_LABELS: Record<string, string> = {
  algorithm: '编程算法',
  database: '数据库',
  frontend: '前端开发',
  backend: '后端接口',
  project: '综合项目',
};

const DIFFICULTY_LABELS: Record<string, string> = {
  basic: '基础',
  practice: '练习',
  advanced: '进阶',
};

function emptyProfile(studentId: string): StudentProfile {
  return {
    studentId,
    overallLevel: 'beginner' as StudentProfile['overallLevel'],
    overallScore: 0,
    knowledgeMastery: [],
    abilityDimensions: [],
    totalSubmissions: 0,
    acceptedSubmissions: 0,
    acceptedRate: 0,
    avgAttempts: 0,
    learningHours: 0,
    updatedAt: new Date().toISOString(),
  };
}

export default function ProfilePage() {
  const navigate = useNavigate();
  const user = useAuthStore((s) => s.user);
  const studentId = user?.id || '5';
  const [profile, setProfile] = useState<StudentProfile | null>(null);
  const [recommendations, setRecommendations] = useState<RecommendedTask[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    let cancelled = false;
    async function load() {
      setLoading(true);
      setError('');
      try {
        const [prof, recs] = await Promise.all([
          profileService.getProfile(studentId),
          recommendationService.list(studentId).catch(() => []),
        ]);
        if (cancelled) return;
        setProfile(prof || emptyProfile(studentId));
        setRecommendations(recs || []);
      } catch (err) {
        if (cancelled) return;
        setError(err instanceof Error ? err.message : '学习画像加载失败');
      } finally {
        if (!cancelled) setLoading(false);
      }
    }
    load();
    return () => {
      cancelled = true;
    };
  }, [studentId]);

  const safeProfile = useMemo(() => profile || emptyProfile(studentId), [profile, studentId]);
  const acceptedSubmissions = safeProfile.acceptedSubmissions ?? Math.round(safeProfile.totalSubmissions * safeProfile.acceptedRate / 100);
  const levelLabel = LEVEL_LABELS[safeProfile.overallLevel] || safeProfile.overallLevel;
  const weakCount = safeProfile.knowledgeMastery.filter((item) => item.mastery < 60).length;
  const strongCount = safeProfile.knowledgeMastery.filter((item) => item.mastery >= 60).length;

  if (loading) return <div className="flex justify-center py-16"><LoadingSpinner size="lg" /></div>;
  if (error) return <ErrorState title="学习画像加载失败" message={error} onRetry={() => window.location.reload()} />;

  return (
    <div className="space-y-6">
      <div className="gold-border-left">
        <h1 className="page-title">学习画像</h1>
        <p className="page-subtitle">根据你的真实提交记录统计通过率、提交次数、知识点掌握情况和推荐练习。</p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card className="flex items-center gap-4">
          <div className="w-12 h-12 bg-gold-50 rounded-xl flex items-center justify-center">
            <Award size={24} className="text-gold-500" />
          </div>
          <div>
            <p className="text-2xl font-display text-navy-800">{safeProfile.overallScore}</p>
            <p className="text-xs text-navy-400">综合评分</p>
          </div>
        </Card>
        <Card className="flex items-center gap-4">
          <div className="w-12 h-12 bg-blue-50 rounded-xl flex items-center justify-center">
            <Target size={24} className="text-blue-600" />
          </div>
          <div>
            <p className="text-2xl font-display text-navy-800">{formatPercent(safeProfile.acceptedRate)}</p>
            <p className="text-xs text-navy-400">通过率</p>
            <p className="text-[11px] text-navy-300">{acceptedSubmissions}/{safeProfile.totalSubmissions} 已通过</p>
          </div>
        </Card>
        <Card className="flex items-center gap-4">
          <div className="w-12 h-12 bg-green-50 rounded-xl flex items-center justify-center">
            <Code2 size={24} className="text-green-600" />
          </div>
          <div>
            <p className="text-2xl font-display text-navy-800">{safeProfile.totalSubmissions}</p>
            <p className="text-xs text-navy-400">提交次数</p>
          </div>
        </Card>
        <Card className="flex items-center gap-4">
          <div className="w-12 h-12 bg-purple-50 rounded-xl flex items-center justify-center">
            <Star size={24} className="text-purple-600" />
          </div>
          <div>
            <p className="text-2xl font-display text-navy-800">{levelLabel}</p>
            <p className="text-xs text-navy-400">当前水平</p>
          </div>
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <Card className="flex items-center gap-4">
          <TrendingUp size={22} className="text-green-600" />
          <div className="flex-1">
            <p className="text-sm text-navy-500">平均每题尝试</p>
            <p className="text-xl font-display text-navy-800">{safeProfile.avgAttempts} 次</p>
          </div>
        </Card>
        <Card className="flex items-center gap-4">
          <BookOpen size={22} className="text-red-500" />
          <div className="flex-1">
            <p className="text-sm text-navy-500">薄弱知识点</p>
            <p className="text-xl font-display text-navy-800">{weakCount} 个</p>
          </div>
        </Card>
        <Card className="flex items-center gap-4">
          <Clock size={22} className="text-gold-500" />
          <div className="flex-1">
            <p className="text-sm text-navy-500">学习时长估计</p>
            <p className="text-xl font-display text-navy-800">{safeProfile.learningHours} 小时</p>
          </div>
        </Card>
      </div>

      <Card padding="lg">
        <div className="flex items-center justify-between mb-3">
          <h2 className="font-display text-navy-800">学习进度概览</h2>
          <span className="text-xs text-navy-400">最近更新：{new Date(safeProfile.updatedAt).toLocaleString('zh-CN')}</span>
        </div>
        <div className="space-y-3">
          <ProgressBar value={safeProfile.acceptedRate} label="通过率" color="green" />
          <ProgressBar value={safeProfile.overallScore} label="综合评分" color="gold" />
          <ProgressBar value={Math.min(100, strongCount * 20)} label="已掌握知识点" color="blue" />
        </div>
      </Card>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card padding="lg">
          <h2 className="font-display text-navy-800 mb-2">能力维度分析</h2>
          <SkillRadarChart dimensions={safeProfile.abilityDimensions || []} />
        </Card>

        <Card padding="lg">
          <h2 className="font-display text-navy-800 mb-4">知识点掌握情况</h2>
          {safeProfile.knowledgeMastery.length > 0 ? (
            <KnowledgeTree items={safeProfile.knowledgeMastery} />
          ) : (
            <p className="text-sm text-navy-400 py-8 text-center">还没有足够的提交记录。完成一次运行或提交后，这里会显示薄弱知识点。</p>
          )}
        </Card>
      </div>

      <Card padding="lg">
        <div className="flex items-center justify-between mb-4">
          <h2 className="font-display text-navy-800">个性化推荐练习</h2>
          <Button variant="ghost" size="sm" onClick={() => navigate('/tasks')}>
            查看全部 <ArrowRight size={14} />
          </Button>
        </div>
        <div className="space-y-3">
          {recommendations.slice(0, 5).map((rec) => (
            <div
              key={rec.taskId}
              className="flex items-center justify-between p-3 rounded-lg hover:bg-cream-100 cursor-pointer transition-colors border border-navy-50"
              onClick={() => navigate(`/tasks/${rec.taskId}`)}
            >
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 mb-1">
                  <Badge variant={rec.priority <= 2 ? 'error' : 'warning'} size="sm">
                    优先级 {rec.priority}
                  </Badge>
                  <span className="text-sm font-medium text-navy-700 truncate">{rec.title}</span>
                </div>
                <p className="text-xs text-navy-400">{rec.reason}</p>
              </div>
              <div className="flex items-center gap-3 shrink-0 ml-3">
                <span className="text-xs text-navy-400">
                  {TASK_TYPE_LABELS[rec.taskType] || rec.taskType} · {DIFFICULTY_LABELS[rec.difficulty] || rec.difficulty}
                </span>
                <ArrowRight size={14} className="text-navy-300" />
              </div>
            </div>
          ))}
          {recommendations.length === 0 && (
            <p className="text-sm text-navy-400 text-center py-4">暂无推荐。完成更多任务后，系统会根据薄弱知识点推荐练习。</p>
          )}
        </div>
      </Card>
    </div>
  );
}
