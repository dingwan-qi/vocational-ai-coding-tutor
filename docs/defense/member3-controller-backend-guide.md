# 成员三：主控调度、业务后端与数据库讲解文档

## 1. 该成员负责什么

成员三负责系统“中枢”。前端请求先到业务后端，业务后端保存用户、课程、题目、提交、测评结果和 AI 记录，再按流程调用成员一 AI 服务、成员二测评服务、成员五画像推荐服务。多Agent里的 ControllerAgent 和 Orchestrator 也属于这个调度核心。

## 2. 该成员需要重点掌握的目录

- `backend/`：FastAPI 业务后端。
- `backend/app/agents/controller_agent.py`：根据意图生成执行计划。
- `backend/app/agents/orchestrator.py`：串起 InteractionAgent、ControllerAgent 和计划中的 Agent。
- `backend/app/agents/models.py`：AgentState、AgentTrace、请求和响应结构。
- `backend/app/routers/`：认证、课程、任务、提交、AI、画像、资源、多Agent接口。
- `backend/app/services/`：业务服务和外部服务客户端。
- `database/`：SQLModel 数据库连接和实体。
- `scripts/`：本地演示启动、停止、检查脚本。

## 3. 文件逐项解释

### `backend/app/agents/models.py`

文件用途：定义多Agent共享状态和接口结构。

核心类：`AgentIntent`、`TraceStatus`、`AgentTrace`、`AgentProcessRequest`、`AgentState`、`AgentProcessResponse`。

输入：前端或测试脚本传来的 sessionId、studentId、message、task、submission、studentProfile、currentHintLevel。

输出：session、intent、agentPlan、agentTrace、evaluationResult、retrievedKnowledge、aiHint。

答辩一句话：AgentState 是多个 Agent 之间传递信息的共享黑板。

### `backend/app/agents/controller_agent.py`

文件用途：根据 `intent` 制定执行计划。

核心逻辑：调试、解释错误、请求提示会走 `CodeEvaluationAgent -> RetrievalAgent -> AnalysisTutorAgent`；知识提问会跳过测评，只走 `RetrievalAgent -> AnalysisTutorAgent`。

是否大模型：否，规则型路由。

答辩一句话：ControllerAgent 是主控调度Agent，决定本轮问题需要哪些Agent参与。

### `backend/app/agents/orchestrator.py`

文件用途：多Agent编排器。

核心流程：加载或创建会话 → 追加学生消息 → 运行 InteractionAgent → 运行 ControllerAgent → 按 agentPlan 依次运行其他 Agent → 追加助手回复 → 保存会话。

sessionId作用：复用同一个 `AgentState`，保存多轮对话上下文。当前保存方式是内存字典，重启后丢失。

### `backend/app/services/client_service.py`

文件用途：统一调用外部成员服务。

调用关系：`call_evaluation` 调用成员二 8002；`call_ai_diagnose/hint/chat/review` 调用成员一 AI 服务；`get_profile/get_recommendations/get_teacher_analysis` 调用成员五服务。

异常处理：HTTP 异常时返回保守结构，避免前端崩溃。

### `backend/app/services/submission_service.py`

文件用途：提交核心业务流程。

核心流程：保存 Submission → 调用成员二测评 → 保存 EvaluationResult → 更新 Submission 状态 → 如果是正式提交则调用 AI 诊断 → 保存 AIRecord 和 HintUsageLog。

### `backend/app/main.py`

文件用途：FastAPI 应用入口。启动时建表、种子数据；注册路由；设置 CORS；提供 `/api/health`。

安全说明：当前 `allow_origins=["*"]` 和默认 `SECRET_KEY` 适合本地演示，正式部署要收紧。

### `database/connection.py` 和 `database/models/*.py`

文件用途：数据库连接和实体。当前演示默认 SQLite，`DB_TYPE=mysql` 时可切换 MySQL。

核心实体：User、Course、Task、TestCase、LearningTask、Submission、EvaluationResult、AIRecord、AbilityProfile、Recommendation、HintUsageLog、KnowledgePoint。

## 4. 核心代码逐段解释

`ControllerAgent._run` 中的 if/elif 是动态路由规则。知识提问没有代码，所以跳过评测；代码调试必须先评测，才能知道真实错误。

`MultiAgentOrchestrator.process` 是完整多Agent执行入口。它先归一化请求，再运行交互识别和主控计划，然后遍历 `agentPlan`。每个 Agent 的 trace 由 `BaseAgent` 自动记录。

`ServiceClient.call_evaluation` 把后端 Pydantic 请求转成 JSON，并兼容 `sourceCode` 和 `code` 字段。失败时返回 `SYSTEM_ERROR`。

`SubmissionService.create_submission` 是普通学生做题流程，不是多Agent演示流程。它直接串联数据库、测评服务和 AI 服务。

## 5. 本成员模块运行流程

前端登录 → 后端 JWT 验证 → 学生打开题目 → 提交代码 → 业务后端查任务和测试点 → 调用测评服务 → 保存测评和提交状态 → 调用 AI 诊断 → 前端查看结果和 AI 提示。

多Agent演示流程：前端 `/agents` → `/api/agents/process` → InteractionAgent → ControllerAgent → 评测/检索/分析 → 返回真实 `agentTrace`。

## 6. 本成员答辩演示内容

演示页面：Swagger 的 `/api/health`、`/api/agents/health`，前端多Agent演示页。

展示代码：`orchestrator.py`、`controller_agent.py`、`client_service.py`、`submission_service.py`、数据库模型。

讲法：后端是系统总线，负责保存数据、统一接口、调用各成员服务，并把多Agent执行过程结构化返回给前端。

错误时解释：如果某个外部服务没开，client_service 会返回降级结构；但真实评测或真实 AI 结果需要对应服务在线。

## 7. 当前真实实现情况

- 已实现：业务后端、数据库表、提交流程、多Agent接口、服务代理。
- 规则实现：ControllerAgent 路由。
- 工具调用：测评、AI、画像推荐服务 HTTP 调用。
- 本地存储：SQLite 演示库。
- 风险：默认 JWT 密钥、CORS 全开放、Agent 会话内存保存、部分中文字符串有编码损坏痕迹。

## 8. 本成员最可能被问的问题

1. 问：ControllerAgent 为什么是主控？答：它根据意图决定后续调用哪些 Agent。
2. 问：知识提问为什么跳过测评？答：没有代码和测试点时测评没有意义，直接检索知识并回答。
3. 问：代码调试为什么要先测评？答：先用真实测试点发现错误，再让 AI 解释。
4. 问：AgentTrace 从哪来？答：每个 Agent 继承 BaseAgent，运行时自动记录。
5. 问：sessionId 有什么用？答：关联多轮对话和共享状态。
6. 问：多轮记忆持久化了吗？答：多Agent会话是内存保存，AI聊天记录会保存到数据库 AIRecord；内存会话重启丢失。
7. 问：数据库用 MySQL 吗？答：本地演示默认 SQLite，配置可切换 MySQL。
8. 问：外部服务地址在哪里配？答：`backend/app/config.py` 的 `AI_SERVICE_URL`、`EVALUATION_SERVICE_URL`、`RECOMMENDATION_SERVICE_URL`。
9. 问：某服务失败怎么办？答：client_service 返回降级结构，前端不会直接崩溃。
10. 问：生产环境还要改什么？答：CORS、JWT密钥、沙箱隔离、持久化会话和密钥管理。

## 当前真实实现状态总览

- 业务后端：FastAPI + SQLModel，当前本地健康检查 8090 在线，数据库模式为 SQLite 演示库。
- 多Agent后端：真实返回 `agentTrace`，但 InteractionAgent、ControllerAgent、AnalysisTutorAgent 均为本地规则/模板逻辑。
- 成员一独立 AI 服务：`ai-tutor-service` 当前健康检查显示 `llmMode=real`，项目中已配置模型 Key（文档中已隐藏），会调用 OpenAI 兼容 `/chat/completions`；没有 Key 时按代码会降级到 Mock。
- 成员二测评服务：源码为 Spring Boot 4 + Gradle，支持 Java/Python/SQL 真执行；当前终端未配置 `JAVA_HOME`，本次自动测试未能启动，但项目中已有 2026-07-29 的 23 条接口验证证据。
- 成员五服务：当前 8094 运行的是 `app_dynamic.py`，会读取 `demo.db` 动态计算画像、推荐和教师分析；`app.py` 是更简单的 Mock 占位服务。
- 前端：React + Vite + Monaco Editor；当前 3000 未启动，源码显示运行/提交、AI助教、多Agent演示均走真实后端接口。
