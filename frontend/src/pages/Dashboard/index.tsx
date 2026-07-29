import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Card } from '@/components/common/Card';
import { Button } from '@/components/common/Button';
import { LoadingSpinner } from '@/components/common/LoadingSpinner';
import { HeatmapChart } from '@/components/student/HeatmapChart';
import { ProgressBar } from '@/components/student/ProgressBar';
import { useAuthStore } from '@/stores/authStore';
import { courseService } from '@/services/courses';
import { profileService } from '@/services/profile';
import { recommendationService } from '@/services/recommendations';
import type { Course, StudentProfile, RecommendedTask } from '@/types/models';
import { BookOpen, Code2, Target, TrendingUp, ArrowRight, Clock } from 'lucide-react';
import { formatPercent, timeAgo } from '@/utils/formatters';
import { TASK_TYPE_LABELS, DIFFICULTY_LABELS, type TaskType, type Difficulty } from '@/types/enums';

export default function DashboardPage() {
  const navigate = useNavigate();
  const user = useAuthStore((s) => s.user);
  const [courses, setCourses] = useState<Course[]>([]);
  const [profile, setProfile] = useState<StudentProfile | null>(null);
  const [recommendations, setRecommendations] = useState<RecommendedTask[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadData() {
      try {
        const studentId = user?.id || '5';
        const [coursesData, profileData, recsData] = await Promise.all([
          courseService.list({ pageSize: 6 }),
          profileService.getProfile(studentId).catch(() => null),
          recommendationService.list(studentId).catch(() => []),
        ]);
        setCourses(coursesData.items || []);
        setProfile(profileData);
        setRecommendations(recsData || []);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, [user?.id]);

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <LoadingSpinner size="lg" />
      </div>
    );
  }

  const acceptedSubmissions = profile
    ? profile.acceptedSubmissions ?? Math.round(profile.totalSubmissions * profile.acceptedRate / 100)
    : 0;

  const heatmapData = Array.from({ length: 35 }, (_, i) => ({
    date: `第${i + 1}天`,
    count: Math.floor(Math.random() * 5),
  }));

  return (
    <div className="space-y-6">
      <div className="gold-border-left">
        <h1 className="page-title">你好，{user?.name || '同学'}！</h1>
        <p className="page-subtitle">继续你的编程学习之旅</p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card className="flex items-center gap-4">
          <div className="w-12 h-12 bg-blue-50 rounded-xl flex items-center justify-center">
            <BookOpen size={24} className="text-blue-600" />
          </div>
          <div>
            <p className="text-2xl font-display text-navy-800">{courses.length}</p>
            <p className="text-xs text-navy-400">在读课程</p>
          </div>
        </Card>
        <Card className="flex items-center gap-4">
          <div className="w-12 h-12 bg-green-50 rounded-xl flex items-center justify-center">
            <Code2 size={24} className="text-green-600" />
          </div>
          <div>
            <p className="text-2xl font-display text-navy-800">{profile?.totalSubmissions || 0}</p>
            <p className="text-xs text-navy-400">提交次数</p>
          </div>
        </Card>
        <Card className="flex items-center gap-4">
          <div className="w-12 h-12 bg-yellow-50 rounded-xl flex items-center justify-center">
            <Target size={24} className="text-yellow-600" />
          </div>
          <div>
            <p className="text-2xl font-display text-navy-800">{formatPercent(profile?.acceptedRate || 0)}</p>
            <p className="text-xs text-navy-400">通过率</p>
            <p className="text-[11px] text-navy-300">{acceptedSubmissions}/{profile?.totalSubmissions || 0} 已通过</p>
          </div>
        </Card>
        <Card className="flex items-center gap-4">
          <div className="w-12 h-12 bg-purple-50 rounded-xl flex items-center justify-center">
            <TrendingUp size={24} className="text-purple-600" />
          </div>
          <div>
            <p className="text-2xl font-display text-navy-800">{profile?.overallScore || 0}</p>
            <p className="text-xs text-navy-400">综合评分</p>
          </div>
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-display text-navy-800">我的课程</h2>
            <Button variant="ghost" size="sm" onClick={() => navigate('/courses')}>
              查看全部 <ArrowRight size={14} />
            </Button>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {courses.slice(0, 4).map((course) => (
              <Card key={course.id} hover padding="md" onClick={() => navigate(`/courses/${course.id}`)}>
                <h3 className="font-display text-navy-800 mb-2">{course.name}</h3>
                <p className="text-xs text-navy-500 line-clamp-2 mb-3">{course.description}</p>
                <ProgressBar value={course.progress} size="sm" />
                <div className="flex justify-between items-center mt-2 text-xs text-navy-400">
                  <span>{course.completedCount}/{course.taskCount} 已完成</span>
                  <div className="flex items-center gap-1">
                    <Clock size={12} />
                    <span>{timeAgo(course.createdAt)}</span>
                  </div>
                </div>
              </Card>
            ))}
          </div>
        </div>

        <div className="space-y-6">
          <Card>
            <HeatmapChart data={heatmapData} />
          </Card>

          <Card>
            <h3 className="font-display text-navy-800 mb-3">推荐练习</h3>
            <div className="space-y-2">
              {recommendations.slice(0, 3).map((rec) => (
                <div
                  key={rec.taskId}
                  className="flex items-center justify-between p-2 rounded-lg hover:bg-cream-100 cursor-pointer transition-colors"
                  onClick={() => navigate(`/tasks/${rec.taskId}`)}
                >
                  <div className="min-w-0 flex-1">
                    <p className="text-sm text-navy-700 truncate">{rec.title}</p>
                    <p className="text-xs text-navy-400 mt-0.5">
                      {TASK_TYPE_LABELS[rec.taskType as TaskType]} · {DIFFICULTY_LABELS[rec.difficulty as Difficulty]}
                    </p>
                  </div>
                  <ArrowRight size={14} className="text-navy-300 shrink-0 ml-2" />
                </div>
              ))}
              {recommendations.length === 0 && (
                <p className="text-xs text-navy-400 text-center py-4">完成更多练习后获取推荐</p>
              )}
            </div>
          </Card>
        </div>
      </div>
    </div>
  );
}
