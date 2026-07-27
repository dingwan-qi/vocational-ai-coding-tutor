// ── 任务类型固定值 ──
export enum TaskType {
  ALGORITHM = 'algorithm',
  DATABASE = 'database',
  FRONTEND = 'frontend',
  BACKEND = 'backend',
  PROJECT = 'project',
}

export const TASK_TYPE_LABELS: Record<TaskType, string> = {
  [TaskType.ALGORITHM]: '编程算法',
  [TaskType.DATABASE]: '数据库',
  [TaskType.FRONTEND]: '前端开发',
  [TaskType.BACKEND]: '后端开发',
  [TaskType.PROJECT]: '综合项目',
};

// ── 语言固定值 ──
export enum Language {
  PYTHON = 'python',
  JAVA = 'java',
  C = 'c',
  CPP = 'cpp',
  SQL = 'sql',
  HTML_CSS_JS = 'html-css-js',
  SPRINGBOOT = 'springboot',
  FASTAPI = 'fastapi',
}

export const LANGUAGE_LABELS: Record<Language, string> = {
  [Language.PYTHON]: 'Python',
  [Language.JAVA]: 'Java',
  [Language.C]: 'C',
  [Language.CPP]: 'C++',
  [Language.SQL]: 'SQL',
  [Language.HTML_CSS_JS]: 'HTML+CSS+JS',
  [Language.SPRINGBOOT]: 'Spring Boot',
  [Language.FASTAPI]: 'FastAPI',
};

// ── 测评状态固定值 ──
export enum EvaluationStatus {
  PENDING = 'PENDING',
  RUNNING = 'RUNNING',
  ACCEPTED = 'ACCEPTED',
  PARTIAL_ACCEPTED = 'PARTIAL_ACCEPTED',
  WRONG_ANSWER = 'WRONG_ANSWER',
  COMPILE_ERROR = 'COMPILE_ERROR',
  RUNTIME_ERROR = 'RUNTIME_ERROR',
  TIME_LIMIT_EXCEEDED = 'TIME_LIMIT_EXCEEDED',
  MEMORY_LIMIT_EXCEEDED = 'MEMORY_LIMIT_EXCEEDED',
  SYSTEM_ERROR = 'SYSTEM_ERROR',
}

export const EVALUATION_STATUS_LABELS: Record<EvaluationStatus, string> = {
  [EvaluationStatus.PENDING]: '等待测评',
  [EvaluationStatus.RUNNING]: '正在测评',
  [EvaluationStatus.ACCEPTED]: '全部通过',
  [EvaluationStatus.PARTIAL_ACCEPTED]: '部分通过',
  [EvaluationStatus.WRONG_ANSWER]: '结果错误',
  [EvaluationStatus.COMPILE_ERROR]: '编译错误',
  [EvaluationStatus.RUNTIME_ERROR]: '运行错误',
  [EvaluationStatus.TIME_LIMIT_EXCEEDED]: '运行超时',
  [EvaluationStatus.MEMORY_LIMIT_EXCEEDED]: '内存超限',
  [EvaluationStatus.SYSTEM_ERROR]: '系统错误',
};

// ── 错误类型（成员二标准：按学科分类） ──
export enum ErrorType {
  // 通用编程
  GRAMMAR_MISTAKE = 'grammar_mistake',
  DATA_TYPE_CONFUSE = 'data_type_confuse',
  LOOP_LOGIC_ERROR = 'loop_logic_error',
  BRANCH_LOGIC_ERROR = 'branch_logic_error',
  ARRAY_INDEX_ERROR = 'array_index_error',
  FUNCTION_USE_ERROR = 'function_use_error',
  ALGORITHM_LOGIC_WRONG = 'algorithm_logic_wrong',
  // SQL
  SQL_KEYWORD_ERROR = 'sql_keyword_error',
  JOIN_LOGIC_MISTAKE = 'join_logic_mistake',
  GROUP_AGG_ERROR = 'group_agg_error',
  // 前端
  HTML_TAG_SPEC_ERROR = 'html_tag_spec_error',
  CSS_STYLE_RULE_ERROR = 'css_style_rule_error',
  JS_LOGIC_MISTAKE = 'js_logic_mistake',
  // 后端接口
  REQUEST_METHOD_MISUSE = 'request_method_misuse',
  PARAM_HANDLE_ERROR = 'param_handle_error',
  RESPONSE_STRUCT_ERROR = 'response_struct_error',
  // 兜底
  UNKNOWN_KNOWLEDGE_ERROR = 'unknown_knowledge_error',
}

export const ERROR_TYPE_LABELS: Record<ErrorType, string> = {
  // 通用编程
  [ErrorType.GRAMMAR_MISTAKE]: '语法错误',
  [ErrorType.DATA_TYPE_CONFUSE]: '数据类型混淆',
  [ErrorType.LOOP_LOGIC_ERROR]: '循环逻辑错误',
  [ErrorType.BRANCH_LOGIC_ERROR]: '分支逻辑错误',
  [ErrorType.ARRAY_INDEX_ERROR]: '数组索引错误',
  [ErrorType.FUNCTION_USE_ERROR]: '函数使用���误',
  [ErrorType.ALGORITHM_LOGIC_WRONG]: '算法逻辑错误',
  // SQL
  [ErrorType.SQL_KEYWORD_ERROR]: 'SQL关键字错误',
  [ErrorType.JOIN_LOGIC_MISTAKE]: '连接逻辑错误',
  [ErrorType.GROUP_AGG_ERROR]: '分组聚合错误',
  // 前端
  [ErrorType.HTML_TAG_SPEC_ERROR]: 'HTML标签规范错误',
  [ErrorType.CSS_STYLE_RULE_ERROR]: 'CSS样式规则错误',
  [ErrorType.JS_LOGIC_MISTAKE]: 'JS逻辑错误',
  // 后端接口
  [ErrorType.REQUEST_METHOD_MISUSE]: '请求方法错误',
  [ErrorType.PARAM_HANDLE_ERROR]: '参数处理错误',
  [ErrorType.RESPONSE_STRUCT_ERROR]: '响应结构错误',
  // 兜底
  [ErrorType.UNKNOWN_KNOWLEDGE_ERROR]: '未知错误',
} as const;

// ── 提示等级 ──
export enum HintLevel {
  DIRECTION = 1,   // 思考方向
  KNOWLEDGE = 2,   // 知识点提醒
  ERROR_POSITION = 3, // 错误位置
  LOCAL_SUGGESTION = 4, // 局部修改建议或少量代码片段
  REFERENCE = 5,   // 完整思路或参考代码
}

// ── 提交类型 ──
export enum SubmitType {
  RUN = 'run',
  SUBMIT = 'submit',
}

// ── 难度等级（成员五标准：basic/practice/advanced） ──
export enum Difficulty {
  BASIC = 'basic',
  PRACTICE = 'practice',
  ADVANCED = 'advanced',
}

export const DIFFICULTY_LABELS: Record<Difficulty, string> = {
  [Difficulty.BASIC]: '基础',
  [Difficulty.PRACTICE]: '练习',
  [Difficulty.ADVANCED]: '进阶',
};

// ── 学生等级 ──
export enum StudentLevel {
  BEGINNER = 'beginner',
  INTERMEDIATE = 'intermediate',
  ADVANCED = 'advanced',
}
