// ── 统一接口返回格式 ──
export interface ApiResponse<T = unknown> {
  code: number;
  message: string;
  data: T;
  timestamp: string;
}

// ── 认证 ──
export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  email: string;
  password: string;
  name: string;
}

export interface AuthData {
  token: string;
  user: {
    id: string;
    name: string;
    email: string;
    role: 'student' | 'teacher';
    avatar?: string;
  };
}

// ── 提交 ──
export interface SubmissionRequest {
  studentId: string;
  taskId: string;
  taskType: string;
  language: string;
  sourceCode: string;
  submitType: 'run' | 'submit';
  submittedAt: string;
}

// ── AI 对话 ──
export interface ChatRequest {
  studentId: string;
  submissionId?: string;
  message: string;
  currentHintLevel?: number;
}

// ── 查询参数 ──
export interface CourseQuery {
  keyword?: string;
  taskType?: string;
  page?: number;
  pageSize?: number;
}

export interface TaskQuery {
  courseId?: string;
  taskType?: string;
  difficulty?: string;
  language?: string;
  keyword?: string;
  page?: number;
  pageSize?: number;
}

export interface SubmissionQuery {
  studentId?: string;
  taskId?: string;
  page?: number;
  pageSize?: number;
}
