# ai-tutor-service

面向职业教育编程学习场景的个性化 AI 助教模块。它接收题目、学生提交、综合测评结果和学生画像，返回问题诊断、分层提示、继续追问回答和学习复盘。本项目只实现 AI 助教 REST 服务，不包含学生端、教师端、登录权限、数据库或代码测评引擎。

## 技术栈

- Python 3.11+
- FastAPI
- Pydantic
- Uvicorn
- pytest
- python-dotenv
- OpenAI 兼容大语言模型接口

## 目录结构

```text
ai-tutor-service/
├── app/
│   ├── main.py
│   ├── api/          # REST接口
│   ├── agents/       # 诊断、提示、追问、复盘业务编排
│   ├── services/     # LLM调用、Mock、提示词、响应解析
│   ├── prompts/      # 不同任务类型和动作的提示词
│   ├── schemas/      # Pydantic请求、响应、枚举模型
│   └── core/         # 配置、异常、日志
├── tests/            # pytest测试
├── examples/         # 联调请求JSON样例
├── .env.example
├── requirements.txt
├── README.md
└── start.bat
```

## 安装依赖

```bash
cd ai-tutor-service
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## 环境变量

复制 `.env.example` 为 `.env` 后按需修改：

```text
APP_ENV=development
LLM_MODE=mock
LLM_API_KEY=
LLM_BASE_URL=
LLM_MODEL=
LLM_TEMPERATURE=0.3
```

- Mock模式：`LLM_MODE=mock`，不需要 API Key。
- 真实模型模式：`LLM_MODE=real`，并填写 `LLM_API_KEY`、`LLM_BASE_URL`、`LLM_MODEL`。
- 如果没有 API Key，服务会自动使用 Mock 模式，保证可以启动和测试。

## 启动

Windows：

```text
start.bat
```

命令行：

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

Swagger 文档地址：

```text
http://127.0.0.1:8001/docs
```

健康检查：

```text
GET /health
```

## 接口

所有 AI 接口统一使用嵌套请求结构：

```json
{
  "studentId": "stu_001",
  "task": {},
  "submission": {},
  "evaluationResult": {},
  "studentProfile": {},
  "context": {}
}
```

接口列表：

- `POST /api/ai/diagnose`：问题诊断
- `POST /api/ai/hint`：分层提示
- `POST /api/ai/chat`：继续追问
- `POST /api/ai/review`：学习复盘

统一成功返回：

```json
{
  "code": 200,
  "message": "success",
  "data": {},
  "timestamp": "2026-07-24T10:00:00"
}
```

统一失败返回：

```json
{
  "code": 422,
  "message": "数据校验失败",
  "data": null,
  "timestamp": "2026-07-24T10:00:00"
}
```

## 单文件和多文件提交

单文件算法或 SQL 任务优先使用 `sourceCode`：

```json
{
  "submissionId": "sub_001",
  "sourceCode": "n = int(input())\n..."
}
```

前端、后端和综合项目任务使用 `files`：

```json
{
  "submissionId": "sub_frontend_001",
  "files": [
    {"fileName": "index.html", "content": "<form>...</form>"},
    {"fileName": "main.js", "content": "function validateForm() {...}"}
  ]
}
```

`sourceCode` 和 `files` 至少提供一个，否则返回校验错误。

## 固定枚举值

任务类型：`algorithm`、`database`、`frontend`、`backend`、`project`

语言或技术栈：`python`、`java`、`c`、`cpp`、`sql`、`html-css-js`、`springboot`、`fastapi`

学生水平：`beginner`、`intermediate`、`advanced`

测评状态：`PENDING`、`RUNNING`、`ACCEPTED`、`PARTIAL_ACCEPTED`、`WRONG_ANSWER`、`COMPILE_ERROR`、`RUNTIME_ERROR`、`TIME_LIMIT_EXCEEDED`、`MEMORY_LIMIT_EXCEEDED`、`SYSTEM_ERROR`

提示等级：`1` 到 `5`

## Mock覆盖场景

Mock 模式覆盖 Python 循环边界、Java 数组越界、SQL 连接查询、JavaScript 表单校验、后端接口参数校验、前后端路径不一致、多文件前端分析和多文件后端分析。示例请求位于 `examples/`。

## 测试

```bash
pytest
```

测试覆盖健康检查、统一响应、枚举校验、单文件/多文件提交、五级提示安全限制、追问上下文、Mock模式、真实模型失败503和学习复盘结构。

## 后续对接方式

业务后端负责保存用户、课程、任务、提交记录和学习过程，并把综合测评模块生成的 `evaluationResult` 连同 `task`、`submission`、`studentProfile`、`context` 一起调用本服务。前端不需要直接调用大模型，只展示本服务返回的诊断、提示、追问回答和复盘内容。

适合后续扩展的功能包括：接入真实能力画像服务、为不同课程维护更细提示词、增加多轮对话持久化、加入模型返回重试策略、细化更多错误类型、将学习复盘同步给推荐模块。
