import { get, post } from './request';

export interface AgentTrace {
  traceId: string;
  agentName: string;
  action: string;
  status: string;
  startedAt: string;
  finishedAt: string;
  durationMs: number;
  inputSummary: string;
  outputSummary: string;
  retryCount: number;
  errorMessage?: string | null;
}

export interface AgentProcessResult {
  session: {
    sessionId: string;
    studentId: string;
    codeVersion: number;
    currentHintLevel: number;
    createdAt: string;
    updatedAt: string;
  };
  intent: string;
  agentPlan: string[];
  agentTrace: AgentTrace[];
  evaluationResult: Record<string, any>;
  retrievedKnowledge: Array<Record<string, any>>;
  aiHint: Record<string, any>;
  nextSuggestion: string;
  finalResponse: Record<string, any>;
}

const gradeDemoCode = `n = int(input())
scores = list(map(int, input().split()))

total = 0
pass_count = 0
excellent_count = 0

for score in scores:
    total += score

    if score > 60:
        pass_count += 1

    if score > 85
        excellent_count += 1

average = total / (n - 1)
sorted_scores = scores.sort(reverse=True)

print(f"{average:.2f}")
print(max(scores))
print(pass_count)
print(excellent_count)
print(*sorted_scores)`;

export function runAgentDemo(hintLevel = 1) {
  return post<AgentProcessResult>('/agents/process', {
    studentId: '5',
    message: '请帮我调试这个学生成绩分析程序，先给分层提示，不要直接给答案。',
    currentHintLevel: hintLevel,
    task: {
      taskId: 'agent_grade_demo',
      title: '学生成绩分析程序',
      taskType: 'algorithm',
      language: 'python',
      difficulty: 'practice',
      description: '输入学生人数和成绩，输出平均分、最高分、及格人数、优秀人数和成绩降序排序。',
      knowledgePoints: [
        { knowledgePointId: 'python_syntax_colon', knowledgePointName: 'Python语法冒号' },
        { knowledgePointId: 'boundary_ge', knowledgePointName: '边界条件' },
        { knowledgePointId: 'average_divisor', knowledgePointName: '平均值计算' },
        { knowledgePointId: 'list_sort_none', knowledgePointName: '列表排序' },
      ],
    },
    submission: {
      submissionId: `agent_demo_${Date.now()}`,
      sourceCode: gradeDemoCode,
    },
  });
}

export function getAgentHealth() {
  return get<Record<string, any>>('/agents/health');
}
