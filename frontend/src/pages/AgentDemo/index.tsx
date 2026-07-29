import { useEffect, useState } from 'react';
import type { ReactNode } from 'react';
import { Activity, Brain, CheckCircle2, GitBranch, Play, ShieldCheck } from 'lucide-react';
import { runAgentDemo, getAgentHealth, type AgentProcessResult } from '@/services/agents';

export default function AgentDemo() {
  const [health, setHealth] = useState<Record<string, any> | null>(null);
  const [result, setResult] = useState<AgentProcessResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [hintLevel, setHintLevel] = useState(1);
  const [error, setError] = useState('');

  useEffect(() => {
    getAgentHealth().then(setHealth).catch(() => setHealth(null));
  }, []);

  async function handleRun() {
    setLoading(true);
    setError('');
    try {
      const data = await runAgentDemo(hintLevel);
      setResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : '多Agent流程运行失败');
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-6">
      <section className="bg-white border border-navy-100 rounded-lg p-5">
        <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <h1 className="text-2xl font-semibold text-navy-900">多Agent运行演示</h1>
            <p className="mt-2 text-sm text-navy-500">
              展示交互Agent、主控调度Agent、代码评测Agent、检索Agent、分析与辅导Agent的真实执行轨迹。
            </p>
          </div>
          <div className="flex items-center gap-3">
            <select
              value={hintLevel}
              onChange={(event) => setHintLevel(Number(event.target.value))}
              className="h-10 rounded-lg border border-navy-200 px-3 text-sm"
            >
              {[1, 2, 3, 4, 5].map((level) => (
                <option key={level} value={level}>提示等级 {level}</option>
              ))}
            </select>
            <button
              onClick={handleRun}
              disabled={loading}
              className="inline-flex h-10 items-center gap-2 rounded-lg bg-navy-800 px-4 text-sm font-medium text-white disabled:opacity-60"
            >
              <Play size={16} />
              {loading ? '运行中' : '运行示例'}
            </button>
          </div>
        </div>
        {health && (
          <div className="mt-4 flex flex-wrap gap-2 text-xs text-navy-500">
            {(health.agents || []).map((agent: string) => (
              <span key={agent} className="rounded-full bg-cream-200 px-3 py-1">{agent}</span>
            ))}
          </div>
        )}
        {error && <p className="mt-3 text-sm text-red-600">{error}</p>}
      </section>

      {result && (
        <>
          <section className="grid gap-4 lg:grid-cols-4">
            <Metric icon={<GitBranch size={18} />} label="识别意图" value={result.intent} />
            <Metric icon={<Activity size={18} />} label="测评状态" value={String(result.evaluationResult.evaluationStatus || '-')} />
            <Metric icon={<CheckCircle2 size={18} />} label="候选修复验证" value={String(result.finalResponse.internalVerification?.verifiedStatus || '未生成')} />
            <Metric icon={<ShieldCheck size={18} />} label="是否展示代码" value={result.finalResponse.shouldShowCode ? '允许' : '不允许'} />
          </section>

          <section className="grid gap-5 xl:grid-cols-[1.1fr_0.9fr]">
            <div className="bg-white border border-navy-100 rounded-lg p-5">
              <h2 className="mb-4 text-lg font-semibold text-navy-900">Agent执行轨迹</h2>
              <div className="space-y-3">
                {result.agentTrace.map((trace, index) => (
                  <div key={trace.traceId} className="border-l-4 border-navy-700 bg-cream-100 p-3">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div className="font-medium text-navy-900">{index + 1}. {trace.agentName}</div>
                      <span className="text-xs text-navy-500">{trace.status} · {trace.durationMs}ms</span>
                    </div>
                    <p className="mt-1 text-sm text-navy-600">{trace.action}</p>
                    <p className="mt-1 text-xs text-navy-400">{trace.outputSummary}</p>
                  </div>
                ))}
              </div>
            </div>

            <div className="bg-white border border-navy-100 rounded-lg p-5">
              <h2 className="mb-4 text-lg font-semibold text-navy-900">共享状态</h2>
              <dl className="space-y-3 text-sm">
                <Row label="sessionId" value={result.session.sessionId} />
                <Row label="codeVersion" value={String(result.session.codeVersion)} />
                <Row label="agentPlan" value={result.agentPlan.join(' -> ')} />
                <Row label="score" value={String(result.evaluationResult.score ?? 0)} />
                <Row label="errorType" value={String(result.evaluationResult.possibleErrorType || '-')} />
              </dl>
            </div>
          </section>

          <section className="grid gap-5 xl:grid-cols-2">
            <div className="bg-white border border-navy-100 rounded-lg p-5">
              <h2 className="mb-4 text-lg font-semibold text-navy-900">RAG检索结果</h2>
              <div className="space-y-3">
                {result.retrievedKnowledge.map((item) => (
                  <div key={item.knowledgeId} className="rounded-lg border border-navy-100 p-3">
                    <div className="flex items-center justify-between gap-2">
                      <h3 className="text-sm font-medium text-navy-900">{item.title}</h3>
                      <span className="text-xs text-navy-400">相似度 {item.similarity}</span>
                    </div>
                    <p className="mt-2 text-sm text-navy-500">{item.content}</p>
                    <p className="mt-2 text-xs text-navy-300">{item.source}</p>
                  </div>
                ))}
              </div>
            </div>

            <div className="bg-white border border-navy-100 rounded-lg p-5">
              <h2 className="mb-4 flex items-center gap-2 text-lg font-semibold text-navy-900">
                <Brain size={18} />
                分析与辅导Agent输出
              </h2>
              <div className="space-y-4 text-sm text-navy-600">
                <p><strong className="text-navy-900">诊断：</strong>{result.finalResponse.diagnosis}</p>
                <p><strong className="text-navy-900">提示：</strong>{result.finalResponse.hint}</p>
                <p><strong className="text-navy-900">引导问题：</strong>{result.finalResponse.guidingQuestion}</p>
                <p><strong className="text-navy-900">下一步：</strong>{result.nextSuggestion}</p>
                <div className="rounded-lg bg-cream-100 p-3 text-xs">
                  <div>候选修复是否返回学生：{String(result.finalResponse.internalVerification?.candidateFixReturnedToStudent)}</div>
                  <div>后台验证状态：{String(result.finalResponse.internalVerification?.verifiedStatus || '-')}</div>
                </div>
              </div>
            </div>
          </section>
        </>
      )}
    </div>
  );
}

function Metric({ icon, label, value }: { icon: ReactNode; label: string; value: string }) {
  return (
    <div className="bg-white border border-navy-100 rounded-lg p-4">
      <div className="flex items-center gap-2 text-navy-500">{icon}<span className="text-sm">{label}</span></div>
      <div className="mt-2 break-words text-lg font-semibold text-navy-900">{value}</div>
    </div>
  );
}

function Row({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <dt className="text-xs text-navy-400">{label}</dt>
      <dd className="mt-1 break-words text-navy-800">{value}</dd>
    </div>
  );
}
