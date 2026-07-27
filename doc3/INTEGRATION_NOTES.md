# 对接注意事项

> 本文档列出各成员与业务后端对接时需要对齐的关键点，联调前请逐项确认。

---

## 一、服务端口分配

| 模块 | 成员 | 默认端口 | 说明 |
|------|------|---------|------|
| 业务后端 | 成员三 | **8000** | 前端唯一入口，所有业务数据由此转发 |
| AI助教 | 成员一 | **8001** | 业务后端通过HTTP调用 |
| 综合测评 | 成员二 | **8002** | 业务后端通过HTTP调用 |
| 个性化推荐 | 成员五 | **8003** | 业务后端通过HTTP代理转发 |

**要求**：各模块启动时使用以上端口，或通过环境变量统一配置。生产环境可修改，但联调阶段请保持一致。

---

## 二、统一外层返回格式

```json
{
  "code": 200,
  "message": "success",
  "data": {},
  "timestamp": "2026-07-23T18:30:00"
}
```

| code | 含义 |
|------|------|
| 200 | 成功 |
| 400 | 请求参数错误（代码为空、字段缺失等） |
| 401 | 未登录 |
| 403 | 无权限 |
| 404 | 资源不存在 |
| 422 | 数据校验失败 |
| 500 | 服务内部错误 |

**要求**：各模块所有接口必须将真实业务数据放在 `data` 字段内返回，不要直接返回裸数据。

---

## 三、固定枚举值

### 3.1 任务类型 taskType

```
algorithm   — 基础编程和算法题
database    — SQL和数据库题
frontend    — HTML/CSS/JS前端题
backend     — 后端接口开发题
project     — 前后端综合项目题
```

### 3.2 编程语言/技术栈 language

```
python       java         c            cpp
sql          html-css-js  springboot   fastapi
```

### 3.3 测评状态 evaluationStatus

```
PENDING              — 等待测评
RUNNING              — 正在测评
ACCEPTED             — 全部通过
PARTIAL_ACCEPTED     — 部分通过
WRONG_ANSWER         — 结果错误
COMPILE_ERROR        — 编译错误
RUNTIME_ERROR        — 运行错误
TIME_LIMIT_EXCEEDED  — 运行超时
MEMORY_LIMIT_EXCEEDED— 内存超限
SYSTEM_ERROR         — 测评服务内部错误
```

### 3.4 学生水平 level

```
beginner     — 初级
intermediate — 中级
advanced     — 高级
```

### 3.5 提示等级 hintLevel

```
1 — 思考方向引导
2 — 知识点提示
3 — 错误位置指出
4 — 详细讲解
5 — 参考代码展示
```

### 3.6 学习阶段 learningStage

```
foundation     — 基础
application    — 应用
advanced       — 进阶
comprehensive  — 综合
```

### 3.7 难度等级 difficulty

```
easy    medium    hard
```

---

## 四、与各成员的具体接口约定

### 4.1 AI助教部分需要对齐的事项

业务后端通过 **HTTP POST** 调用以下接口，所有请求体必须包含完整的嵌套结构：

```json
{
  "studentId": "stu_001",
  "task": {},
  "submission": {},
  "evaluationResult": {},
  "studentProfile": {
    "level": "beginner",
    "currentHintLevel": 1,
    "previousErrorCount": 0
  },
  "context": {}
}
```

| 接口 | URL | 业务后端传参要点 |
|------|-----|-----------------|
| 问题诊断 | `POST /api/ai/diagnose` | 首次提交时调用，传入完整 task + submission + evaluationResult |
| 分层提示 | `POST /api/ai/hint` | studentId + submissionId + requestedHintLevel(1~5) |
| 学生追问 | `POST /api/ai/chat` | 附 conversationHistory（历史问答） |
| 学习复盘 | `POST /api/ai/review` | 附 previousAIRecords（历史诊断记录） |

**成员一返回时必须遵守的事项**：
- 统一放入 `data` 字段
- `code` 失败时返回 422（校验失败）或 503（模型不可用）
- diagnosis、hint、question 字段不能为空字符串（至少有一个有效内容）
- hintLevel 必须在 1~5 范围内
- `knowledgePoints` 使用 `common.problem.understanding` 这种点分层级格式

### 4.2 综合测评部分需要对齐的事项

业务后端通过 **HTTP POST** 调用：

```
POST /api/evaluations
```

请求体：
```json
{
  "submissionId": "sub_20260723183000_123456",
  "taskId": "task_001",
  "taskType": "algorithm",
  "language": "python",
  "sourceCode": "学生提交的代码",
  "timeLimit": 2000,
  "memoryLimit": 128,
  "testCases": [
    {
      "input": "测试输入",
      "expectedOutput": "预期输出",
      "score": 10,
      "isHidden": false
    }
  ]
}
```

**成员二返回时必须遵守的事项**：

1. **通用字段**（所有任务类型都必须返回）：
```json
{
  "submissionId": "sub_xxx",
  "evaluationStatus": "ACCEPTED",
  "score": 100,
  "passedCount": 5,
  "totalCount": 5,
  "executionTime": 120,
  "memoryUsage": 15.5,
  "errorLine": 0,
  "errorMessage": "",
  "actualOutput": "",
  "expectedOutput": "",
  "possibleErrorType": "",
  "relatedKnowledgePoints": ["common.control.loop"],
  "testCaseResults": []
}
```

2. **SQL 任务扩展字段**：
```json
{
  "expectedColumns": ["id", "name"],
  "actualColumns": ["id", "name"],
  "expectedRowCount": 10,
  "actualRowCount": 10
}
```

3. **前端任务扩展字段**：
```json
{
  "checks": [
    {
      "checkType": "element_exists|style_check|interaction|api_call",
      "description": "检查项描述",
      "passed": true,
      "message": ""
    }
  ]
}
```

4. **后端任务扩展字段**：
```json
{
  "apiResults": [
    {
      "method": "POST",
      "path": "/api/login",
      "expectedStatusCode": 200,
      "actualStatusCode": 200,
      "scenario": "正常登录",
      "passed": true,
      "message": ""
    }
  ]
}
```

5. **possibleErrorType 使用固定值**（由成员二最终确认）：
   - SYNTAX_ERROR、COMPILE_ERROR、RUNTIME_ERROR
   - LOGIC_ERROR、BOUNDARY_ERROR
   - INPUT_FORMAT_ERROR、OUTPUT_FORMAT_ERROR
   - SQL_SYNTAX_ERROR、SQL_RESULT_ERROR
   - FRONTEND_CHECK_ERROR、API_STATUS_ERROR
   - VALIDATION_ERROR、SECURITY_ERROR
   - TIME_LIMIT_EXCEEDED、MEMORY_LIMIT_EXCEEDED
   - DEBUGGING_SKILL_GAP、ENGINEERING_PROCESS_ISSUE

6. **relatedKnowledgePoints 必须使用知识草稿中的 knowledgePointId**：
   - 如 `common.control.loop`、`python.string.index`、`sql.join.inner`
   - 不能自行编造不在草稿中的知识点ID



### 4.4 前端需要对齐的事项

前端**只调用业务后端（端口8000）**，不直连测评或AI服务。

| 接口 | 用途 |
|------|------|
| `POST /api/auth/register` | 注册 |
| `POST /api/auth/login` | 登录（返回JWT，后续请求加 `Authorization: Bearer <token>`） |
| `GET /api/courses` | 课程列表 |
| `POST /api/courses/{id}/students` | 加入课程 |
| `GET /api/tasks?courseId=&taskType=&language=` | 题目列表 |
| `GET /api/tasks/{id}` | 题目详情（含测试用例） |
| `POST /api/submissions` | **提交代码（核心入口）** |
| `GET /api/submissions/{submissionId}` | 提交结果（含测评+AI诊断） |
| `POST /api/submissions/{submissionId}/hint` | 请求下一级提示 |
| `POST /api/submissions/{submissionId}/chat` | 追问AI |
| `POST /api/submissions/{submissionId}/review` | 学习复盘 |
| `GET /api/profiles/{studentId}` | 能力画像 |
| `GET /api/recommendations/{studentId}` | 推荐练习 |
| `GET /api/knowledge-points?domain=` | 知识点列表 |

**提交代码时的请求体格式**：

```json
{
  "studentId": "stu_001",
  "learningTaskId": 1,
  "taskId": "1",
  "taskType": "algorithm",
  "language": "python",
  "sourceCode": "print('hello')",
  "submitType": "run",
  "submittedAt": "2026-07-26T18:30:00"
}
```

- `submitType` 为 `"run"` 时只运行不记录；为 `"submit"` 时触发AI诊断并计入学习记录
- 多文件任务使用 `files` 数组替代 `sourceCode`

---

## 五、联调前必检清单

请各成员在联调前逐项确认：

- [ ] **端口**：确认各自服务端口与第一节一致
- [ ] **外层格式**：所有接口返回 `{ code, message, data, timestamp }` 结构
- [ ] **字段命名**：全部使用小驼峰（camelCase），无下划线
- [ ] **时间格式**：统一 `2026-07-23T18:30:00` 格式
- [ ] **枚举值**：taskType、language、evaluationStatus 使用第四节固定值，不自行新增
- [ ] **knowledgePointId**：使用知识草稿中的点分层级ID，不自编
- [ ] **分数**：score/mastery 统一 0~100 整数
- [ ] **hintLevel**：1~5，不越界
- [ ] **错误返回**：失败时 code 不为 200，message 有可读描述
- [ ] **数据校验**：必填字段为空时返回 400/422，不返回 500

---

- 联调遇到字段不匹配、状态码不一致等问题，核对本文档的约定值后找本人沟通
