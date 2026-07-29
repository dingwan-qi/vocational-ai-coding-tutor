import type { TaskType, Language, EvaluationStatus, Difficulty, StudentLevel, HintLevel, ErrorType, SubmitType } from './enums';

// 鈹€鈹€ 鐭ヨ瘑鐐癸紙鎴愬憳浜旀爣鍑嗭細ID + 鍚嶇О锛?鈹€鈹€
export interface KnowledgePoint {
  knowledgePointId: string;
  knowledgePointName: string;
}

// 鈹€鈹€ 鐢ㄦ埛 鈹€鈹€
export interface User {
  id: string;
  name: string;
  email: string;
  role: 'student' | 'teacher';
  avatar?: string;
  createdAt?: string;
}

// 鈹€鈹€ 璇剧▼ 鈹€鈹€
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

// 鈹€鈹€ 浠诲姟 鈹€鈹€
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
  timeLimit: number;       // 姣
  memoryLimit: number;     // MB
  testCaseCount: number;
  testCases?: TestCase[];
  template?: string;        // 浠ｇ爜妯℃澘
  createdAt: string;
}

// 鈹€鈹€ 娴嬭瘯鐢ㄤ緥锛堟垚鍛樹簲鏍囧噯锛歝aseId/input/expectedOutput/score/isHidden锛?鈹€鈹€
export interface TestCase {
  caseId: string;          // 鎴愬憳浜旀爣鍑嗗瓧娈?
  id?: string;             // 鍏煎鏃у瓧娈?
  input: string;
  expectedOutput: string;
  score: number;           // 0-100锛屽悓涓€棰樻€诲垎100锛堟垚鍛樹簲鏂板锛?
  isHidden: boolean;
}

// 鈹€鈹€ 鎻愪氦璁板綍 鈹€鈹€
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

// 鈹€鈹€ 娴嬭瘎缁撴灉 鈹€鈹€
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
  // SQL 鎵╁睍
  expectedColumns?: string[];
  actualColumns?: string[];
  expectedRowCount?: number;
  actualRowCount?: number;
  // 鍓嶇鎵╁睍
  checks?: FrontendCheck[];
  // 鍚庣鎵╁睍
  apiResults?: ApiCheckResult[];
}

export interface TestCaseResult {
  caseId: string;          // 鎴愬憳浜旀爣鍑嗗瓧娈?
  id?: string;             // 鍏煎鏃у瓧娈?
  input: string;
  expectedOutput: string;
  actualOutput: string;
  score?: number;          // 鎴愬憳浜旀柊澧烇細璇ョ敤渚嬪緱鍒?
  passed?: boolean;
  status?: string;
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

// 鈹€鈹€ AI 璇婃柇 鈹€鈹€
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

// 鈹€鈹€ AI 瀵硅瘽娑堟伅 鈹€鈹€
export interface ChatMessage {
  id: string;
  role: 'student' | 'assistant';
  content: string;
  hintLevel?: HintLevel;
  knowledgePoints?: KnowledgePoint[];
  timestamp: string;
}

// 鈹€鈹€ AI 瀛︿範澶嶇洏 鈹€鈹€
export interface LearningReview {
  submissionId: string;
  summary: string;
  strengths: string[];
  weaknesses: string[];
  codeSuggestions: string[];
  nextSteps: string[];
}

// 鈹€鈹€ 鑳藉姏鐢诲儚 鈹€鈹€
export interface StudentProfile {
  studentId: string;
  overallLevel: StudentLevel;
  overallScore: number;
  knowledgeMastery: KnowledgeMastery[];
  abilityDimensions: AbilityDimension[];
  totalSubmissions: number;
  acceptedSubmissions: number;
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

// 鈹€鈹€ 鎺ㄨ崘浠诲姟 鈹€鈹€
export interface RecommendedTask {
  taskId: string;
  title: string;
  taskType: TaskType;
  difficulty: Difficulty;
  knowledgePoints: KnowledgePoint[];
  reason: string;
  priority: number;
}

// 鈹€鈹€ 瀛︿範璧勬簮 鈹€鈹€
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

// 鈹€鈹€ 鍒嗛〉 鈹€鈹€
export interface PaginatedResult<T> {
  items: T[];
  total: number;
  page: number;
  pageSize: number;
}
