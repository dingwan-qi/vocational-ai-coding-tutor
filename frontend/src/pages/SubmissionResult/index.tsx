import { useEffect, useState, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Card } from '@/components/common/Card';
import { Button } from '@/components/common/Button';
import { Badge } from '@/components/common/Badge';
import { LoadingSpinner } from '@/components/common/LoadingSpinner';
import { ErrorState } from '@/components/common/ErrorState';
import { StatusBadge } from '@/components/student/StatusBadge';
import { ScoreDisplay } from '@/components/student/ScoreDisplay';
import { TestCaseResult as TestCaseResultComponent } from '@/components/student/TestCaseResult';
import { HintCard } from '@/components/student/HintCard';
import { Breadcrumb } from '@/components/layout/Breadcrumb';
import { submissionService } from '@/services/submissions';
import { aiService } from '@/services/ai';
import type { Submission, EvaluationResult, AIDiagnosis } from '@/types/models';
import { EvaluationStatus, HintLevel } from '@/types/enums';
import { AlertCircle, Clock, Cpu, MessageSquare, ArrowRight, RotateCw } from 'lucide-react';
import { formatDuration, formatMemoryUsage } from '@/utils/formatters';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

export default function SubmissionResultPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [submission, setSubmission] = useState<Submission | null>(null);
  const [evaluation, setEvaluation] = useState<EvaluationResult | null>(null);
  const [diagnosis, setDiagnosis] = useState<AIDiagnosis | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [currentHintLevel, setCurrentHintLevel] = useState(0);

  const loadData = useCallback(async () => {
    if (!id) return;
    setLoading(true);
    setError('');
    try {
      const sub = await submissionService.getById(id);
      setSubmission(sub);
      if (sub.status !== EvaluationStatus.PENDING && sub.status !== EvaluationStatus.RUNNING) {
        const [evalData, diagData] = await Promise.all([
          submissionService.getEvaluation(id),
          aiService.getDiagnosis(id).catch(() => null),
        ]);
        setEvaluation(evalData);
        setDiagnosis(diagData);
        if (diagData?.hintLevel) setCurrentHintLevel(diagData.hintLevel);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : '加载失败');
    } finally {
      setLoading(false);
    }
  }, [id]);

  useEffect(() => { loadData(); }, [loadData]);

  // 轮询运行中状态
  useEffect(() => {
    if (submission?.status === EvaluationStatus.PENDING || submission?.status === EvaluationStatus.RUNNING) {
      const timer = setInterval(loadData, 2000);
      return () => clearInterval(timer);
    }
  }, [submission?.status, loadData]);

  function handleRequestMoreHint() {
    navigate(`/ai-assistant/${id}`);
  }

  if (loading) return <div className="flex justify-center py-16"><LoadingSpinner size="lg" /></div>;
  if (error) return <ErrorState message={error} onRetry={loadData} />;
  if (!submission) return <ErrorState title="提交记录不存在" />;

  const isRunning = submission.status === EvaluationStatus.PENDING || submission.status === EvaluationStatus.RUNNING;
  const isAccepted = submission.status === EvaluationStatus.ACCEPTED;

  return (
    <div className="space-y-6 max-w-4xl mx-auto">
      <Breadcrumb items={[
        { label: '任务列表', path: '/tasks' },
        ...(submission.taskId ? [{ label: '任务详情', path: `/tasks/${submission.taskId}` }] : []),
        { label: '提交结果' },
      ]} />

      {/* 状态横幅 */}
      <Card padding="lg" className={isRunning ? 'animate-pulse' : ''}>
        <div className="flex flex-col sm:flex-row items-center gap-6">
          {isRunning ? (
            <div className="text-center flex-1">
              <RotateCw size={48} className="animate-spin text-blue-500 mx-auto mb-2" />
              <h2 className="text-xl font-display text-navy-800">正在测评中...</h2>
              <p className="text-sm text-navy-500 mt-1">请稍候，系统正在运行你的代码</p>
            </div>
          ) : evaluation ? (
            <>
              <div className="shrink-0">
                <ScoreDisplay
                  score={evaluation.score}
                  passedCount={evaluation.passedCount}
                  totalCount={evaluation.totalCount}
                  status={evaluation.evaluationStatus}
                />
              </div>
              <div className="flex-1 space-y-3">
                <div className="flex items-center gap-3">
                  <StatusBadge status={evaluation.evaluationStatus} />
                  {evaluation.executionTime !== undefined && (
                    <span className="flex items-center gap-1 text-xs text-navy-500">
                      <Clock size={12} /> {formatDuration(evaluation.executionTime)}
                    </span>
                  )}
                  {evaluation.memoryUsage !== undefined && (
                    <span className="flex items-center gap-1 text-xs text-navy-500">
                      <Cpu size={12} /> {formatMemoryUsage(evaluation.memoryUsage)}
                    </span>
                  )}
                </div>
                {!isAccepted && evaluation.errorMessage && (
                  <div className="flex items-start gap-2 p-3 bg-red-50 rounded-lg text-sm text-red-600">
                    <AlertCircle size={16} className="shrink-0 mt-0.5" />
                    <div>
                      <span className="font-medium">错误信息：</span>
                      {evaluation.errorLine && <span className="font-medium">第 {evaluation.errorLine} 行 </span>}
                      {evaluation.errorMessage}
                    </div>
                  </div>
                )}
              </div>
            </>
          ) : (
            <div className="text-center flex-1 py-4">
              <StatusBadge status={submission.status} />
            </div>
          )}
        </div>
      </Card>

      {/* 测试用例详情 */}
      {evaluation && evaluation.testCaseResults && evaluation.testCaseResults.length > 0 && (
        <Card padding="lg">
          <h2 className="font-display text-navy-800 mb-4">测试用例详情</h2>
          <div className="space-y-3">
            {evaluation.testCaseResults.map((tc, idx) => (
              <TestCaseResultComponent key={tc.id} result={tc} index={idx} />
            ))}
          </div>
          {/* 前端检查 */}
          {evaluation.checks && evaluation.checks.length > 0 && (
            <div className="mt-6">
              <h3 className="font-display text-navy-700 mb-3">前端检查结果</h3>
              <div className="space-y-2">
                {evaluation.checks.map((check, idx) => (
                  <div key={idx} className={`p-3 rounded-lg text-sm ${check.passed ? 'bg-green-50 text-green-700' : 'bg-red-50 text-red-700'}`}>
                    {check.passed ? '✓' : '✗'} {check.description}
                    {check.detail && <span className="text-xs opacity-75 ml-1">({check.detail})</span>}
                  </div>
                ))}
              </div>
            </div>
          )}
          {/* 后端检查 */}
          {evaluation.apiResults && evaluation.apiResults.length > 0 && (
            <div className="mt-6">
              <h3 className="font-display text-navy-700 mb-3">API 检查结果</h3>
              <div className="space-y-2">
                {evaluation.apiResults.map((api, idx) => (
                  <div key={idx} className={`p-3 rounded-lg text-sm ${api.passed ? 'bg-green-50 text-green-700' : 'bg-red-50 text-red-700'}`}>
                    {api.passed ? '✓' : '✗'} {api.method} {api.path} — {api.scenario}
                    <span className="text-xs opacity-75 ml-2">
                      (预期 {api.expectedStatusCode}，实际 {api.actualStatusCode})
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </Card>
      )}

      {/* AI 诊断 */}
      {diagnosis && (
        <Card padding="lg">
          <div className="flex items-center gap-2 mb-4">
            <MessageSquare size={20} className="text-gold-500" />
            <h2 className="font-display text-navy-800">AI 智能分析</h2>
          </div>

          <div className="prose prose-sm max-w-none text-navy-600 mb-4">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>{diagnosis.diagnosis}</ReactMarkdown>
          </div>

          <HintCard
            hint={diagnosis.hint}
            hintLevel={diagnosis.hintLevel}
            question={diagnosis.question}
            knowledgePoints={diagnosis.knowledgePoints}
            onRequestMore={diagnosis.hintLevel < HintLevel.REFERENCE ? handleRequestMoreHint : undefined}
          />

          {diagnosis.learningSuggestion && (
            <div className="mt-4 p-3 bg-cream-100 rounded-lg">
              <p className="text-xs text-navy-400 mb-1">学习建议</p>
              <p className="text-sm text-navy-600">{diagnosis.learningSuggestion}</p>
            </div>
          )}

          <div className="mt-4 flex justify-end gap-3">
            <Button variant="outline" onClick={handleRequestMoreHint}>
              <MessageSquare size={16} /> AI 对话
            </Button>
            <Button variant="ghost" onClick={() => navigate(`/editor/${submission.taskId}`)}>
              修改代码 <ArrowRight size={14} />
            </Button>
          </div>
        </Card>
      )}
    </div>
  );
}
