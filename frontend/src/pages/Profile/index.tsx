import { useEffect, useState } from 'react';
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
import { StudentLevel, TASK_TYPE_LABELS, DIFFICULTY_LABELS, type TaskType, type Difficulty } from '@/types/enums';
import { formatPercent } from '@/utils/formatters';
import { TrendingUp, Target, BookOpen, Code2, ArrowRight, Award, Star } from 'lucide-react';

const LEVEL_LABELS: Record<StudentLevel, string> = {
  [StudentLevel.BEGINNER]: '初学者',
  [StudentLevel.INTERMEDIATE]: '进阶者',
  [StudentLevel.ADVANCED]: '高阶者',
};

export default function ProfilePage() {
  const navigate = useNavigate();
  const user = useAuthStore((s) => s.user);
  const [profile, setProfile] = useState<StudentProfile | null>(null);
  const [recommendations, setRecommendations] = useState<RecommendedTask[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    async function load() {
      try {
        const [prof, recs] = await Promise.all([
          profileService.getProfile(user?.id || 'stu_001'),
          recommendationService.list(user?.id || 'stu_001').catch(() => []),
        ]);
        setProfile(prof);
        setRecommendations(recs || []);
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
  if (!profile) return <ErrorState title="暂无学习画像" message="完成一些任务后再来查看" />;

  const levelLabel = LEVEL_LABELS[profile.overallLevel] || profile.overallLevel;

  return (
    <div className="space-y-6">
      <div className="gold-border-left">
        <h1 className="page-title">学习画像</h1>
        <p className="page-subtitle">你的个人能力图谱与学习数据分析</p>
      </div>

      {/* 概览卡片 */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card className="flex items-center gap-4">
          <div className="w-12 h-12 bg-gold-50 rounded-xl flex items-center justify-center">
            <Award size={24} className="text-gold-500" />
          </div>
          <div>
            <p className="text-2xl font-display text-navy-800">{profile.overallScore}</p>
            <p className="text-xs text-navy-400">综合评分</p>
          </div>
        </Card>
        <Card className="flex items-center gap-4">
          <div className="w-12 h-12 bg-blue-50 rounded-xl flex items-center justify-center">
            <Target size={24} className="text-blue-600" />
          </div>
          <div>
            <p className="text-2xl font-display text-navy-800">{formatPercent(profile.acceptedRate)}</p>
            <p className="text-xs text-navy-400">通过率</p>
          </div>
        </Card>
        <Card className="flex items-center gap-4">
          <div className="w-12 h-12 bg-green-50 rounded-xl flex items-center justify-center">
            <Code2 size={24} className="text-green-600" />
          </div>
          <div>
            <p className="text-2xl font-display text-navy-800">{profile.totalSubmissions}</p>
            <p className="text-xs text-navy-400">总提交数</p>
          </div>
        </Card>
        <Card className="flex items-center gap-4">
          <div className="w-12 h-12 bg-purple-50 rounded-xl flex items-center justify-center">
            <Star size={24} className="text-purple-600" />
          </div>
          <div>
            <p className="text-2xl font-display text-navy-800">{levelLabel}</p>
            <p className="text-xs text-navy-400">当前等级</p>
          </div>
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* 能力雷达图 */}
        <Card padding="lg">
          <h2 className="font-display text-navy-800 mb-2">能力维度分析</h2>
          <SkillRadarChart dimensions={profile.abilityDimensions} />
        </Card>

        {/* 知识点掌握情况 */}
        <Card padding="lg">
          <h2 className="font-display text-navy-800 mb-4">知识点掌握情况</h2>
          <KnowledgeTree items={profile.knowledgeMastery} />
        </Card>
      </div>

      {/* 推荐练习 */}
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
                  {TASK_TYPE_LABELS[rec.taskType as TaskType]} · {DIFFICULTY_LABELS[rec.difficulty as Difficulty]}
                </span>
                <ArrowRight size={14} className="text-navy-300" />
              </div>
            </div>
          ))}
          {recommendations.length === 0 && (
            <p className="text-sm text-navy-400 text-center py-4">暂无推荐，继续完成任务后获取</p>
          )}
        </div>
      </Card>
    </div>
  );
}
