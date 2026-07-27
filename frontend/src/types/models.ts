import type { TaskType, Language, EvaluationStatus, Difficulty, StudentLevel, HintLevel, ErrorType, SubmitType } from './enums';

// ── 知识点（成员五标准：ID + 名称） ──
export interface KnowledgePoint {
  knowledgePointId: string;
  knowledgePointName: string;
}

// ── 用户 ──
export interface User {
  id: string;
  name: string;
  email: string;
  role: 'student' | 'teacher';
  avatar?: string;
  createdAt?: string;
}

// ── 课程 ──
export interface Course {
  id: string;
  name: string;
  description: string;
  coverImage?: string;
  taskTypes: TaskType[];
  taskCount: number;
  completedCount: number;
  progress: number; // 0-100
  createdAt: string;
}

// ── 任务 ──
export interface Task {
  id: string;
  courseId: string;
  courseName?: string;
  title: string;
  description: string;
  taskType: TaskType;
  language: Language;
  difficulty: Difficulty;
  knowledgePoints: KnowledgePoint[];
  timeLimit: number;       // 毫秒
  memoryLimit: number;     // MB
  testCaseCount: number;
  testCases?: TestCase[];
  template?: string;        // 代码模板
  createdAt: string;
}

// ── 测试用例（成员五标准：caseId/input/expectedOutput/score/isHidden） ──
export interface TestCase {
  caseId: string;          // 成员五标准字段
  id?: string;             // 兼容旧字段
  input: string;
  expectedOutput: string;
  score: number;           // 0-100，同一题总分100（成员五新增）
  isHidden: boolean;
}

// ── 提交记录 ──
export interface Submission {
  id: string;
  studentId: string;
  taskId: string;
  taskType: TaskType;
  language: Language;
  sourceCode: string;
  submitType: SubmitType;
  status: EvaluationStatus;
  score: number;
  passedCount: number;
  totalCount: number;
  executionTime?: number;
  memoryUsage?: number;
  submittedAt: string;
}

// ── 测评结果 ──
export interface EvaluationResult {
  submissionId: string;
  evaluationStatus: EvaluationStatus;
  score: number;
  passedCount: number;
  totalCount: number;
  executionTime?: number;
  memoryUsage?: number;
  errorLine?: number;
  errorMessage?: string;
  actualOutput?: string;
  expectedOutput?: string;
  possibleErrorType?: ErrorType;
  relatedKnowledgePoints: string[];
  testCaseResults: TestCaseResult[];
  // SQL 扩展
  expectedColumns?: string[];
  actualColumns?: string[];
  expectedRowCount?: number;
  actualRowCount?: number;
  // 前端扩展
  checks?: FrontendCheck[];
  // 后端扩展
  apiResults?: ApiCheckResult[];
}

export interface TestCaseResult {
  caseId: string;          // 成员五标准字段
  id?: string;             // 兼容旧字段
  input: string;
  expectedOutput: string;
  actualOutput: string;
  score?: number;          // 成员五新增：该用例得分
  passed: boolean;
  isHidden: boolean;
}

export interface FrontendCheck {
  category: 'structure' | 'style' | 'interaction' | 'api';
  description: string;
  passed: boolean;
  detail?: string;
}

export interface ApiCheckResult {
  method: string;
  path: string;
  expectedStatusCode: number;
  actualStatusCode: number;
  passed: boolean;
  scenario: string;
}

// ── AI 诊断 ──
export interface AIDiagnosis {
  id: string;
  submissionId: string;
  diagnosis: string;
  errorType: ErrorType;
  knowledgePoints: KnowledgePoint[];
  hintLevel: HintLevel;
  hint: string;
  question: string;
  shouldShowCode: boolean;
  referenceCode?: string;
  learningSuggestion: string;
  createdAt: string;
}

// ── AI 对话消息 ──
export interface ChatMessage {
  id: string;
  role: 'student' | 'assistant';
  content: string;
  hintLevel?: HintLevel;
  knowledgePoints?: KnowledgePoint[];
  timestamp: string;
}

// ── AI 学习复盘 ──
export interface LearningReview {
  submissionId: string;
  summary: string;
  strengths: string[];
  weaknesses: string[];
  codeSuggestions: string[];
  nextSteps: string[];
}

// ── 能力画像 ──
export interface StudentProfile {
  studentId: string;
  overallLevel: StudentLevel;
  overallScore: number;
  knowledgeMastery: KnowledgeMastery[];
  abilityDimensions: AbilityDimension[];
  totalSubmissions: number;
  acceptedRate: number;
  avgAttempts: number;
  learningHours: number;
  updatedAt: string;
}

export interface KnowledgeMastery {
  knowledgePoint: string;
  mastery: number;         // 0-100
  correctRate: number;     // 0-100
  hintCount: number;
  errorCount: number;
  lastPracticed: string;
}

export interface AbilityDimension {
  dimension: string;       // programming, database, frontend, backend, debugging, independentProblemSolving
  score: number;           // 0-100
  label: string;
}

// ── 推荐任务 ──
export interface RecommendedTask {
  taskId: string;
  title: string;
  taskType: TaskType;
  difficulty: Difficulty;
  knowledgePoints: KnowledgePoint[];
  reason: string;
  priority: number;
}

// ── 学习资源 ──
export interface Resource {
  id: string;
  courseId: string;
  courseName: string;
  title: string;
  description: string;
  fileType: string;
  fileSize: number;
  downloadUrl: string;
  createdAt: string;
}

// ── 分页 ──
export interface PaginatedResult<T> {
  items: T[];
  total: number;
  page: number;
  pageSize: number;
}
