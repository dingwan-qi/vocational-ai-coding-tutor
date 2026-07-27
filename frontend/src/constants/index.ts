import type { EvaluationStatus } from '@/types/enums';
import { TaskType, Language, Difficulty, HintLevel } from '@/types/enums';

// ── API 基础 ──
export const API_BASE_URL = '/api';
export const TOKEN_KEY = 'auth_token';
export const USER_KEY = 'auth_user';
export const CODE_CACHE_PREFIX = 'code_cache_';

// ── 测评状态颜色映射 ──
export const STATUS_COLORS: Record<EvaluationStatus, { bg: string; text: string }> = {
  PENDING: { bg: 'bg-gray-100', text: 'text-gray-600' },
  RUNNING: { bg: 'bg-blue-50', text: 'text-blue-600' },
  ACCEPTED: { bg: 'bg-green-50', text: 'text-green-600' },
  PARTIAL_ACCEPTED: { bg: 'bg-yellow-50', text: 'text-yellow-600' },
  WRONG_ANSWER: { bg: 'bg-red-50', text: 'text-red-600' },
  COMPILE_ERROR: { bg: 'bg-red-50', text: 'text-red-600' },
  RUNTIME_ERROR: { bg: 'bg-red-50', text: 'text-red-600' },
  TIME_LIMIT_EXCEEDED: { bg: 'bg-orange-50', text: 'text-orange-600' },
  MEMORY_LIMIT_EXCEEDED: { bg: 'bg-orange-50', text: 'text-orange-600' },
  SYSTEM_ERROR: { bg: 'bg-gray-100', text: 'text-gray-600' },
} as const;

// ── 任务类型颜色 ──
export const TASK_TYPE_COLORS: Record<TaskType, string> = {
  [TaskType.ALGORITHM]: 'bg-blue-100 text-blue-700',
  [TaskType.DATABASE]: 'bg-purple-100 text-purple-700',
  [TaskType.FRONTEND]: 'bg-amber-100 text-amber-700',
  [TaskType.BACKEND]: 'bg-emerald-100 text-emerald-700',
  [TaskType.PROJECT]: 'bg-rose-100 text-rose-700',
};

// ── 难度颜色 ──
export const DIFFICULTY_COLORS: Record<Difficulty, string> = {
  [Difficulty.BASIC]: 'bg-green-100 text-green-700',
  [Difficulty.PRACTICE]: 'bg-yellow-100 text-yellow-700',
  [Difficulty.ADVANCED]: 'bg-red-100 text-red-700',
};

// ── 语言模板代码 ──
export const LANGUAGE_TEMPLATES: Record<Language, string> = {
  [Language.PYTHON]: '# 请在此编写 Python 代码\n\ndef solution():\n    # TODO: 实现你的解决方案\n    pass\n\nif __name__ == "__main__":\n    solution()',
  [Language.JAVA]: 'public class Main {\n    public static void main(String[] args) {\n        // TODO: 实现你的解决方案\n    }\n}',
  [Language.C]: '#include <stdio.h>\n\nint main() {\n    // TODO: 实现你的解决方案\n    return 0;\n}',
  [Language.CPP]: '#include <iostream>\nusing namespace std;\n\nint main() {\n    // TODO: 实现你的解决方案\n    return 0;\n}',
  [Language.SQL]: '-- 请在此编写 SQL 语句\nSELECT ',
  [Language.HTML_CSS_JS]: '<!-- HTML 结构 -->\n<div id="app">\n  <h1>Hello World</h1>\n</div>\n\n<style>\n/* CSS 样式 */\n#app {\n  text-align: center;\n}\n</style>\n\n<script>\n// JavaScript 逻辑\nconsole.log("Hello World");\n</script>',
  [Language.SPRINGBOOT]: '// Spring Boot Controller\n@RestController\n@RequestMapping("/api")\npublic class DemoController {\n    \n    @GetMapping("/hello")\n    public ResponseEntity<String> hello() {\n        // TODO: 实现你的解决方案\n        return ResponseEntity.ok("Hello");\n    }\n}',
  [Language.FASTAPI]: 'from fastapi import FastAPI\n\napp = FastAPI()\n\n@app.get("/api/hello")\nasync def hello():\n    """TODO: 实现你的解决方案"""\n    return {"message": "Hello"}',
};

// ── 各任务类型支持的语言 ──
export const TASK_TYPE_LANGUAGES: Record<TaskType, Language[]> = {
  [TaskType.ALGORITHM]: [Language.PYTHON, Language.JAVA, Language.C, Language.CPP],
  [TaskType.DATABASE]: [Language.SQL],
  [TaskType.FRONTEND]: [Language.HTML_CSS_JS],
  [TaskType.BACKEND]: [Language.SPRINGBOOT, Language.FASTAPI],
  [TaskType.PROJECT]: [Language.PYTHON, Language.JAVA, Language.HTML_CSS_JS, Language.SPRINGBOOT, Language.FASTAPI],
};

// ── AI 提示等级信息 ──
export const HINT_LEVEL_INFO: Record<HintLevel, { label: string; description: string }> = {
  [HintLevel.DIRECTION]: { label: '思考方向', description: '引导你思考解题思路' },
  [HintLevel.KNOWLEDGE]: { label: '知识点提醒', description: '提醒相关知识点' },
  [HintLevel.ERROR_POSITION]: { label: '错误位置', description: '指出代码中的错误位置' },
  [HintLevel.LOCAL_SUGGESTION]: { label: '局部建议', description: '提供局部修改建议或少量代码片段' },
  [HintLevel.REFERENCE]: { label: '参考代码', description: '展示完整思路或参考代码' },
};

// ── 能力维度 ──
export const ABILITY_DIMENSIONS = [
  { key: 'programming', label: '编程能力' },
  { key: 'database', label: '数据库' },
  { key: 'frontend', label: '前端开发' },
  { key: 'backend', label: '后端开发' },
  { key: 'debugging', label: '调试能力' },
  { key: 'independentProblemSolving', label: '独立解题' },
] as const;
