# 成员四：交互Agent与学生端前端讲解文档

## 1. 该成员负责什么

成员四负责学生能看到和操作的页面，也负责把学生的点击、输入和代码提交转换为后端接口请求。交互Agent负责识别学生意图，前端负责展示任务、代码编辑器、测评结果、AI提示、学习画像、错题本、资源中心和多Agent轨迹。

## 2. 该成员需要重点掌握的目录

- `frontend/src/pages/`：页面级组件。
- `frontend/src/services/`：前端请求封装。
- `frontend/src/router/index.tsx`：路由配置。
- `frontend/src/stores/`：认证和全局提示状态。
- `frontend/src/components/`：布局、通用组件和学生端展示组件。
- `backend/app/agents/interaction_agent.py`：后端规则型意图识别。

## 3. 文件逐项解释

### `backend/app/agents/interaction_agent.py`

文件用途：识别学生当前请求意图。

核心逻辑：从最后一条对话和代码片段中查关键词，如果有推荐、复盘、提示、报错等词进入对应 intent；如果有 sourceCode，默认是 DEBUG_CODE；否则为 ASK_KNOWLEDGE。

是否大模型：否，是关键词规则。

答辩一句话：InteractionAgent 是学生请求进入多Agent系统的第一道归类器。

### `frontend/src/services/request.ts`

文件用途：Axios 统一请求工具。设置 `baseURL='/api'`，自动带 JWT token，统一处理 401、超时、网络异常和后端错误。

谁调用它：所有 services 文件。

### `frontend/src/services/agents.ts`

文件用途：调用多Agent后端。`runAgentDemo` 内置“学生成绩分析程序”的示例错误代码，点击运行后真实 POST `/agents/process`。

是否写死：示例输入题目和错误代码是预设的，返回结果不是写死的。

### `frontend/src/pages/AgentDemo/index.tsx`

文件用途：多Agent演示页面。展示健康状态、意图、测评状态、候选修复验证、是否展示代码、agentTrace、共享状态、检索结果和分析输出。

### `frontend/src/pages/Editor/index.tsx`

文件用途：在线代码编辑器。使用 `@monaco-editor/react`，支持任务模板、代码缓存、语言切换、运行和提交。

核心接口：运行/提交都调用 `submissionService.create`，也就是 POST `/api/submissions`。

### `frontend/src/pages/SubmissionResult/index.tsx`

文件用途：提交结果页。展示得分、状态、测试用例、错误信息、AI诊断和进入 AI 对话按钮。

### `frontend/src/pages/AIAssistant/index.tsx`

文件用途：AI助教聊天页。会从后端读取历史记录，也会用 localStorage 按 `用户ID + submissionId` 缓存最近消息。

### `frontend/src/router/index.tsx`

文件用途：HashRouter 路由。核心页面包括 `/tasks`、`/editor/:taskId`、`/submissions/:id`、`/ai-assistant/:submissionId`、`/agents`、`/profile`。

## 4. 核心代码逐段解释

`request.ts` 的拦截器先从 localStorage 读取 token，放入 Authorization header。响应拦截器把后端统一 `{code,message,data}` 转为可用数据，错误时抛出 ApiError。

`EditorPage.handleRun` 和 `handleSubmit` 的区别只在 `submitType`：run 只评测，submit 会触发 AI 诊断。

`AgentDemo.handleRun` 调用 `runAgentDemo(hintLevel)`，后端返回后保存到 `result`，页面从 `result.agentTrace` 渲染真实轨迹。

`AIAssistantPage` 的 `storageKey` 使用用户 ID 和提交 ID，说明不同用户、不同提交会保存不同本地聊天记录；带 submissionId 时还会调用后端记录。

## 5. 本成员模块运行流程

学生打开任务 → 进入编辑器 → Monaco 加载模板代码 → 点击运行/提交 → 前端 POST `/api/submissions` → 跳转提交结果页 → 拉取测评和 AI 诊断 → 点击 AI 对话 → POST `/api/ai/chat`。

多Agent演示：打开 `/agents` → 选择提示等级 → 点击运行示例 → POST `/api/agents/process` → 展示 agentTrace。

## 6. 本成员答辩演示内容

演示页面：任务列表、编辑器、提交结果、AI助教、多Agent演示、学习画像。

建议讲法：前端不是只展示静态页面，而是把学生操作转成后端接口请求，并把测评、AI和Agent轨迹可视化。

错误时解释：如果显示网络异常，通常是前端代理对应的后端服务没启动；如果 AI 历史为空，可能是普通聊天只保存在本地或没有 submissionId。

## 7. 当前真实实现情况

- 已实现：登录注册、任务列表、编辑器、提交结果、AI对话、多Agent演示、画像、错题本、资源页面。
- 真实后端：任务、提交、AI、画像、Agent演示均走 `/api` 后端。
- 规则实现：后端 InteractionAgent 是规则识别。
- 预设演示数据：AgentDemo 的题目和错误代码预设，但结果真实来自后端。
- 当前限制：本次检查时前端 3000 未启动。

## 8. 本成员最可能被问的问题

1. 问：在线编辑器用什么？答：`@monaco-editor/react`。
2. 问：运行和提交有什么区别？答：run 只评测，submit 会触发 AI 诊断。
3. 问：agentTrace 是前端写死的吗？答：不是，来自 `/api/agents/process` 返回。
4. 问：AgentDemo 有没有写死？答：示例题和错误代码预设，结果不是写死。
5. 问：前端后端地址怎么配？答：Axios baseURL 是 `/api`，由 Vite 代理或同源后端转发。
6. 问：AI聊天记录怎么保存？答：后端 AIRecord 加本地 localStorage 双重保存。
7. 问：不同用户是否隔离？答：前端缓存 key 包含用户 ID，后端接口也校验当前用户。
8. 问：测评结果怎么展示？答：提交结果页读取 `/submissions/{id}/evaluation`。
9. 问：下一层提示怎么进入？答：点击提交结果页 AI 对话，或在 AI 页面继续问。
10. 问：页面空白怎么办？答：先查后端接口、前端控制台和路由参数。

## 当前真实实现状态总览

- 业务后端：FastAPI + SQLModel，当前本地健康检查 8090 在线，数据库模式为 SQLite 演示库。
- 多Agent后端：真实返回 `agentTrace`，但 InteractionAgent、ControllerAgent、AnalysisTutorAgent 均为本地规则/模板逻辑。
- 成员一独立 AI 服务：`ai-tutor-service` 当前健康检查显示 `llmMode=real`，项目中已配置模型 Key（文档中已隐藏），会调用 OpenAI 兼容 `/chat/completions`；没有 Key 时按代码会降级到 Mock。
- 成员二测评服务：源码为 Spring Boot 4 + Gradle，支持 Java/Python/SQL 真执行；当前终端未配置 `JAVA_HOME`，本次自动测试未能启动，但项目中已有 2026-07-29 的 23 条接口验证证据。
- 成员五服务：当前 8094 运行的是 `app_dynamic.py`，会读取 `demo.db` 动态计算画像、推荐和教师分析；`app.py` 是更简单的 Mock 占位服务。
- 前端：React + Vite + Monaco Editor；当前 3000 未启动，源码显示运行/提交、AI助教、多Agent演示均走真实后端接口。
