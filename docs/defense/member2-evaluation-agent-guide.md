# 成员二：代码评测Agent讲解文档

## 1. 该成员负责什么

成员二负责“学生代码到底对不对”。这一部分不能靠大模型猜测，而是把学生代码放到真实评测服务中运行，用测试点结果判断是否通过，并返回状态、得分、错误类型和每个测试点结果。

## 2. 该成员需要重点掌握的目录

- `evaluation-service/`：Spring Boot 测评服务，提供 `/api/evaluations` 和 `/api/evaluations/health`。
- `evaluation-service/src/main/java/.../controller/`：HTTP 接口入口。
- `evaluation-service/src/main/java/.../service/`：按语言选择 evaluator。
- `evaluation-service/src/main/java/.../evaluator/`：Java、Python、SQL、前端、API 的具体测评逻辑。
- `evaluation-service/src/main/java/.../execution/`：进程运行、临时目录、计分、安全检查和错误分类工具。
- `backend/app/agents/evaluation_agent.py`：业务后端中的代码评测Agent，把多Agent状态转换为测评请求，并做候选修复验证。
- `backend/app/services/client_service.py`：真正向 8002 发送 HTTP 请求的客户端。

## 3. 文件逐项解释

### `backend/app/agents/evaluation_agent.py`

文件用途：业务后端多Agent中的 CodeEvaluationAgent。

实现功能：校验代码是否为空、推断语言、构造 `EvaluationRequest`、调用成员二测评服务、保存 `evaluationAgentTrace`、按规则生成候选修复并再次调用测评服务验证。

核心流程：`VALIDATE_REQUEST` → `SELECT_EVALUATOR` → `RUN_EVALUATION` → `CLASSIFY_ERROR` → `GENERATE_CANDIDATE_FIX` → `VERIFY_CANDIDATE_FIX` → `NORMALIZE_RESULT`。

输入：`AgentState.task`、`AgentState.submission.sourceCode`、测试点、时间和内存限制。

输出：`state.evaluationResult` 和 `state.internalVerification`。

谁调用它：`MultiAgentOrchestrator`。

它调用谁：`service_client.call_evaluation`，也就是成员二 8002 服务。

是否使用大模型：否。

是否使用Mock：否；候选修复是确定性规则，不是 Mock 也不是 LLM。

答辩一句话：CodeEvaluationAgent 是把多Agent流程接到真实代码评测工具上的桥梁。

### `evaluation-service/.../EvaluationController.java`

文件用途：Spring Boot HTTP 入口。

核心接口：`GET /api/evaluations/health` 返回服务状态；`POST /api/evaluations` 接收测评请求并返回统一 `ApiResponse<EvaluationResult>`。

谁调用它：业务后端 `ServiceClient.call_evaluation`、测试脚本、Swagger 或 Postman。

答辩一句话：这是成员二服务对外暴露的统一测评入口。

### `EvaluationService.java`

文件用途：根据 `language` 选择不同 evaluator。

核心逻辑：`java` → JavaEvaluator；`python/py` → PythonEvaluator；`sql` → SqlEvaluator；`html/css/js` → FrontendEvaluator；`api/backend` → ApiEvaluator。

答辩一句话：它是测评服务内部的语言分发器。

### `JavaEvaluator.java`

文件用途：真实编译并运行 Java 控制台程序。

核心流程：检查代码为空 → 安全规则检查 → 识别类名 → 写入临时目录 → 调用 `javac` 编译 → 对每个测试点运行 `java` → 比较输出 → 累加分数 → 删除临时目录。

状态判断：编译失败为 `COMPILE_ERROR`；运行非 0 为 `RUNTIME_ERROR` 或 `MEMORY_LIMIT_EXCEEDED`；输出不一致为 `WRONG_ANSWER`；部分通过为 `PARTIAL_ACCEPTED`；全部通过为 `ACCEPTED`。

### `PythonEvaluator.java`

文件用途：真实运行 Python 代码。

核心流程：安全规则检查 → 写 `main.py` 和 `safe_runner.py` → 先 `py_compile` 做语法检查 → 每个测试点用隔离参数运行 → 比较输出并计分。

特别点：使用 `-I -B -S` 减少外部环境影响，safe runner 尝试设置资源限制。

### `SqlEvaluator.java`

文件用途：使用 H2 内存数据库评测 SQL。

核心流程：为每个测试点创建独立 H2 内存库 → 执行建表和初始化 SQL → 执行学生 SQL → 格式化 ResultSet → 与 expectedOutput 比较 → 支持忽略行顺序。

### `ProcessRunner.java`

文件用途：统一启动外部进程、输入 stdin、收集 stdout/stderr、超时杀进程、限制输出捕获长度。

### `TestCaseScoring.java`

文件用途：把测试点分值归一化到总分 100。支持全部未指定、全部指定、部分指定、总分超过 100 等情况。

### `SourceSecurityValidator.java`

文件用途：轻量源码安全检查。拦截 Python 的 `os/subprocess/socket/open/eval/exec` 等，拦截 Java 的文件、网络、反射和进程启动相关 API。

## 4. 核心代码逐段解释

`EvaluationService.evaluate` 是语言选择入口，它不执行代码，只负责把请求分发给正确 evaluator。

`JavaEvaluator.evaluate` 先处理不可运行的情况，再创建临时目录编译。编译成功后 `runCases` 会按测试点循环运行同一个 class，每个测试点独立输入，最终汇总得分。

`PythonEvaluator.evaluate` 的 `py_compile` 阶段可以把语法错误提前识别为 `COMPILE_ERROR`，这样不会把语法错误误报成运行错误。

`SqlEvaluator.evaluate` 每个测试点都使用新的 H2 内存数据库，避免上一个测试点的数据污染下一个测试点。

`CodeEvaluationAgent` 中候选修复不是给学生看的，它只把候选代码再次送到测评服务验证，验证结果写入 `internalVerification`，前端低等级提示不展示完整代码。

## 5. 本成员模块运行流程

前端提交代码 → 业务后端保存提交 → `SubmissionService` 构造 `EvaluationRequest` → `ServiceClient` 调用 8002 → `EvaluationController` 接收 → `EvaluationService` 选择 evaluator → evaluator 执行多测试点 → 返回 `EvaluationResult` → 业务后端保存到 `evaluation_results`。

## 6. 本成员答辩演示内容

演示页面：代码编辑器、提交结果页、Swagger `/api/evaluations`。

展示代码：`EvaluationService.java` 的语言分发，`PythonEvaluator.java` 或 `JavaEvaluator.java` 的多测试点循环。

建议讲法：大模型不能判断代码是否正确，必须使用测试点真实运行；测评服务负责给出可验证的状态和分数，AI 助教只基于测评结果做教学解释。

错误时解释：如果当前 8002 未启动，会出现测评服务连接失败；这不是算法逻辑错误，而是服务进程没有打开。

## 7. 当前真实实现情况

- 已实现：Java、Python、SQL 多测试点测评。
- 工具调用：业务后端 CodeEvaluationAgent 调用 8002。
- 规则实现：错误类型细分和候选修复使用规则。
- 真实运行证据：`docs/evidence/member2-integration-20260729/summary.json` 记录 23 条接口测试通过。
- 当前限制：本次终端检查中 `JAVA_HOME` 未配置，Gradle 测试未启动；当前 8002 健康检查未在线。

## 8. 本成员最可能被问的问题

1. 问：为什么不用大模型判断代码对错？答：大模型可能猜错，代码正确性必须通过测试点真实运行验证。
2. 问：Java 怎么测？答：写入临时目录，调用 `javac` 编译，再用 `java` 逐测试点运行。
3. 问：Python 怎么测？答：先 `py_compile` 检查语法，再用安全 runner 逐测试点运行。
4. 问：SQL 怎么测？答：每个测试点创建 H2 内存数据库，执行初始化 SQL 后运行学生查询。
5. 问：隐藏测试点会泄露吗？答：隐藏点返回时不包含输入、预期和实际输出，只返回状态和分数。
6. 问：分数怎么算？答：`TestCaseScoring` 把每个测试点权重归一到 100，通过的测试点累加得分。
7. 问：超时怎么处理？答：`ProcessRunner.waitFor(timeoutMs)` 超时后杀进程树。
8. 问：输出太长怎么办？答：`ProcessRunner` 最多捕获 1MB，并标记截断。
9. 问：候选修复是否真实验证？答：是，CodeEvaluationAgent 会把候选修复再次发给测评服务运行。
10. 问：候选修复是否由大模型生成？答：当前不是，是确定性规则生成。

## 当前真实实现状态总览

- 业务后端：FastAPI + SQLModel，当前本地健康检查 8090 在线，数据库模式为 SQLite 演示库。
- 多Agent后端：真实返回 `agentTrace`，但 InteractionAgent、ControllerAgent、AnalysisTutorAgent 均为本地规则/模板逻辑。
- 成员一独立 AI 服务：`ai-tutor-service` 当前健康检查显示 `llmMode=real`，项目中已配置模型 Key（文档中已隐藏），会调用 OpenAI 兼容 `/chat/completions`；没有 Key 时按代码会降级到 Mock。
- 成员二测评服务：源码为 Spring Boot 4 + Gradle，支持 Java/Python/SQL 真执行；当前终端未配置 `JAVA_HOME`，本次自动测试未能启动，但项目中已有 2026-07-29 的 23 条接口验证证据。
- 成员五服务：当前 8094 运行的是 `app_dynamic.py`，会读取 `demo.db` 动态计算画像、推荐和教师分析；`app.py` 是更简单的 Mock 占位服务。
- 前端：React + Vite + Monaco Editor；当前 3000 未启动，源码显示运行/提交、AI助教、多Agent演示均走真实后端接口。
