# 多 Agent 真实执行检查报告

检查时间：2026-07-29 09:27-09:31
检查项目：`C:\Users\lnovo\Desktop\vocational-ai-coding-tutor`
检查方式：读取真实代码、启动本地服务、实际请求后端接口、保存真实返回的 `agentTrace`。

## 一、结论先说清楚

当前项目确实有一条后端多 Agent 执行链路，但要区分两类“AI”：

1. `backend/app/agents` 里的多 Agent 编排链路是真实执行的，不是只在前端写名字。
2. 这条编排链路里的 `AnalysisTutorAgent` 不是直接调用 OpenAI 的大模型 Agent，而是规则型/模板型辅导 Agent。
3. 独立的 `ai-tutor-service` 才是真正读取模型 Key、按 `LLM_MODE` 调用 OpenAI 兼容接口的 AI 助教服务。
4. 当前运行中的 `ai-tutor-service` 健康检查返回 `llmMode=real`，说明当前服务配置为真实模型模式。
5. 如果没有配置 Key，`ai-tutor-service` 会自动进入 `mock`，所以 AI 提示仍能返回，但那时不是大模型生成。

## 二、10 个问题逐项回答

### 1. AnalysisTutorAgent 是否调用真实大模型？

不调用。

证据：

- 文件：`backend/app/agents/analysis_agent.py`
- `AnalysisTutorAgent._run()` 只根据 `intent`、`evaluationResult`、`retrievedKnowledge`、`currentHintLevel` 调用本地函数：
  - `build_hint`
  - `build_knowledge_answer`
  - `build_review`
  - `build_recommendation`
- 代码中没有调用 `LLMService`、OpenAI、`service_client.call_ai_*` 或 HTTP 模型接口。

结论：`AnalysisTutorAgent` 是规则型/模板型 Agent，不是真实大模型 Agent。

### 2. 当前使用的 LLM_MODE 是什么？

当前正在运行的独立 AI 助教服务是 `real`。

实际健康检查：

```json
{
  "service": "ai-tutor-service",
  "status": "UP",
  "llmMode": "real"
}
```

注意：这个 `llmMode=real` 属于 `ai-tutor-service`，不是 `backend/app/agents/analysis_agent.py` 里的 `AnalysisTutorAgent`。

### 3. 项目是否读取 OPENAI_API_KEY 或其他模型 Key？

当前代码读取的是 `LLM_API_KEY`，不是 `OPENAI_API_KEY`。

证据：

- 文件：`ai-tutor-service/app/core/config.py`
- 读取配置：
  - `LLM_MODE`
  - `LLM_API_KEY`
  - `LLM_BASE_URL`
  - `LLM_MODEL`
  - `LLM_TEMPERATURE`

当前 `.env` 中配置了 `LLM_MODE=real` 和 `LLM_MODEL=gpt-4o-mini`，并且存在 `LLM_API_KEY`。报告中不展示 Key 内容。

### 4. 如果没有配置 Key，为什么 AI 提示仍然能返回？

有两个原因：

1. `backend/app/agents/AnalysisTutorAgent` 本身不依赖 Key，它用规则和模板生成提示，所以没有 Key 也能返回。
2. `ai-tutor-service` 如果没有 Key，会把有效模式切换成 `mock`，然后调用 `MockLLMService` 返回模拟提示。

无 Key 临时验证结果：

```json
{
  "envLLMMode": "real",
  "hasApiKey": false,
  "effectiveLLMMode": "mock",
  "health": {
    "data": {
      "llmMode": "mock"
    }
  }
}
```

结论：没有 Key 时返回的 AI 提示不是 OpenAI 真实生成，而是 mock/规则结果。

### 5. 当前是否进入 Mock 模式、规则模式或模板模式？

分情况：

- 当前正在运行的 `ai-tutor-service`：`real` 模式。
- 临时移除 Key 后的 `ai-tutor-service`：`mock` 模式。
- 后端多 Agent 链路中的 `AnalysisTutorAgent`：规则型/模板型模式。
- `RetrievalAgent`：本地关键词/RAG 检索模式。
- `ControllerAgent`、`InteractionAgent`：规则判断模式。
- `CodeEvaluationAgent`：工具调用型 Agent。

### 6. CodeEvaluationAgent 是否真实调用 Java/Python/SQL 测评服务？

是，真实调用。

证据：

- 文件：`backend/app/agents/evaluation_agent.py`
- `CodeEvaluationAgent` 构造 `EvaluationRequest` 后调用：
  - `service_client.call_evaluation(request)`
- 文件：`backend/app/services/client_service.py`
- `call_evaluation()` 通过 HTTP POST 请求：
  - `${EVALUATION_SERVICE_URL}/api/evaluations`
- 当前运行配置：
  - `EVALUATION_SERVICE_URL=http://127.0.0.1:8002`
- Java 测评服务健康检查通过：

```json
{
  "service": "member2-code-evaluation",
  "status": "UP"
}
```

Java 测评服务内部也确实按语言分派：

- 文件：`evaluation-service/src/main/java/.../service/EvaluationService.java`
- `python` -> `PythonEvaluator`
- `java` -> `JavaExecutionEvaluator`
- `sql` -> `SqlExecutionEvaluator`

本次错误代码流程实际返回：

```json
{
  "evaluationStatus": "COMPILE_ERROR",
  "outputSummary": "status=COMPILE_ERROR, score=0"
}
```

### 7. ControllerAgent 是否根据意图动态路由，还是固定顺序调用？

是动态路由，不是所有情况固定顺序。

证据：

- 文件：`backend/app/agents/controller_agent.py`
- 根据 `intent` 选择不同 plan：
  - 调试代码/解释错误/请求提示：`CodeEvaluationAgent -> RetrievalAgent -> AnalysisTutorAgent`
  - 只问知识点：`RetrievalAgent -> AnalysisTutorAgent`
  - 推荐/复盘：`RetrievalAgent -> AnalysisTutorAgent`

本次实际运行也证明：

- 提交错误代码：进入代码测评。
- 只问知识点：跳过代码测评。
- 请求下一层提示且带代码：再次进入代码测评。

### 8. RetrievalAgent 是否执行真实知识检索，还是直接读取固定 JSON？

它执行了本地检索，但不是向量数据库或外部 RAG 服务。

证据：

- 文件：`backend/app/agents/retrieval_agent.py`
- 调用：`retrieve(query, level, limit=5)`
- 文件：`backend/app/agents/knowledge_base.py`
- 知识库来源是代码中的 `KNOWLEDGE_ITEMS` 列表。
- 检索方式是：
  - 分词
  - 关键词计数
  - 相似度计算
  - keyword bonus
  - level bonus

结论：

- 不是直接固定返回同一个 JSON。
- 也不是数据库/向量库级 RAG。
- 更准确说法是：本地内置知识库 + 关键词相似度检索。

### 9. 前端显示的 agentTrace 是真实后端返回，还是前端写死的演示数据？

`agentTrace` 是真实后端返回，不是前端写死。

证据：

- 文件：`frontend/src/services/agents.ts`
- `runAgentDemo()` 调用：
  - `post('/agents/process', {...})`
- 文件：`frontend/src/pages/AgentDemo/index.tsx`
- 页面展示：
  - `result.agentTrace.map(...)`

需要注意：前端的演示题目、错误代码 payload 是前端预设的，但 `agentTrace` 本身来自后端 `/api/agents/process` 返回。

### 10. 每个 Agent 分别调用了哪些工具、接口或模型？

| Agent | 类型标记 | 实际调用内容 | 是否调用大模型 |
|---|---|---|---|
| InteractionAgent | 规则型 Agent | 根据 message 和 sourceCode 关键词判断 intent | 否 |
| ControllerAgent | 规则型/调度 Agent | 根据 intent 生成 agentPlan | 否 |
| CodeEvaluationAgent | 工具调用型 Agent | HTTP 调用 Java 测评服务 `/api/evaluations`，并内部尝试候选修复验证 | 否 |
| RetrievalAgent | 本地检索型 Agent | 调用 `knowledge_base.retrieve()`，必要时调用推荐画像服务 `/api/profiles`、`/api/recommendations` | 否 |
| AnalysisTutorAgent | 规则型/模板型 Agent | 调用 `build_hint`、`build_knowledge_answer` 等本地函数 | 否 |
| ai-tutor-service DiagnosisAgent | 真实大模型 Agent / Mock Agent | 通过 `LLMService` 调 OpenAI 兼容 `/chat/completions`；无 Key 时转 Mock | 是，取决于 `effective_llm_mode` |
| ai-tutor-service HintAgent | 真实大模型 Agent / Mock Agent | 同上，并执行提示等级安全控制 | 是，取决于 `effective_llm_mode` |
| ai-tutor-service ChatAgent | 真实大模型 Agent / Mock Agent | 同上，并执行追问安全控制 | 是，取决于 `effective_llm_mode` |
| ai-tutor-service ReviewAgent | 真实大模型 Agent / Mock Agent | 同上，用于学习复盘 | 是，取决于 `effective_llm_mode` |
| 前端 AgentDemo 页面 | 仅前端展示 | 调用后端接口并展示结果 | 否 |

## 三、三条流程实际运行结果

### 流程 A：提交错误代码

请求内容：提交“学生成绩分析程序”的错误代码，错误包括 `if score > 85` 后缺少冒号。

真实返回：

```json
{
  "intent": "REQUEST_HINT",
  "agentPlan": [
    "CodeEvaluationAgent",
    "RetrievalAgent",
    "AnalysisTutorAgent"
  ],
  "evaluationStatus": "COMPILE_ERROR"
}
```

真实 `agentTrace`：

```json
[
  {
    "agentName": "InteractionAgent",
    "action": "identify_intent_and_normalize_request",
    "status": "SUCCESS",
    "outputSummary": "intent=AgentIntent.REQUEST_HINT"
  },
  {
    "agentName": "ControllerAgent",
    "action": "build_dynamic_agent_plan",
    "status": "SUCCESS",
    "outputSummary": "CodeEvaluationAgent -> RetrievalAgent -> AnalysisTutorAgent"
  },
  {
    "agentName": "CodeEvaluationAgent",
    "action": "run_code_and_verify_test_cases",
    "status": "SUCCESS",
    "outputSummary": "status=COMPILE_ERROR, score=0"
  },
  {
    "agentName": "RetrievalAgent",
    "action": "retrieve_knowledge_and_recommend_tasks",
    "status": "SUCCESS",
    "outputSummary": "retrieved=5"
  },
  {
    "agentName": "AnalysisTutorAgent",
    "action": "analyze_and_generate_guided_response",
    "status": "SUCCESS",
    "outputSummary": "hintLevel=1, showCode=False"
  }
]
```

### 流程 B：只询问一个知识点

请求内容：`What is Python range and why does range(1, n) not include n?`

真实返回：

```json
{
  "intent": "ASK_KNOWLEDGE",
  "agentPlan": [
    "RetrievalAgent",
    "AnalysisTutorAgent"
  ]
}
```

真实 `agentTrace`：

```json
[
  {
    "agentName": "InteractionAgent",
    "action": "identify_intent_and_normalize_request",
    "status": "SUCCESS",
    "outputSummary": "intent=AgentIntent.ASK_KNOWLEDGE"
  },
  {
    "agentName": "ControllerAgent",
    "action": "build_dynamic_agent_plan",
    "status": "SUCCESS",
    "outputSummary": "RetrievalAgent -> AnalysisTutorAgent"
  },
  {
    "agentName": "RetrievalAgent",
    "action": "retrieve_knowledge_and_recommend_tasks",
    "status": "SUCCESS",
    "outputSummary": "retrieved=5"
  },
  {
    "agentName": "AnalysisTutorAgent",
    "action": "analyze_and_generate_guided_response",
    "status": "SUCCESS",
    "outputSummary": "hintLevel=1, showCode=False"
  }
]
```

说明：这个流程没有进入 `CodeEvaluationAgent`，证明路由不是固定顺序。

### 流程 C：请求下一层提示

请求内容：在流程 A 的同一个 session 中发送 `next hint`，并把 `currentHintLevel` 提升到 2。

真实返回：

```json
{
  "intent": "REQUEST_NEXT_HINT",
  "agentPlan": [
    "CodeEvaluationAgent",
    "RetrievalAgent",
    "AnalysisTutorAgent"
  ],
  "evaluationStatus": "COMPILE_ERROR"
}
```

新增 `agentTrace`：

```json
[
  {
    "agentName": "InteractionAgent",
    "action": "identify_intent_and_normalize_request",
    "status": "SUCCESS",
    "outputSummary": "intent=AgentIntent.REQUEST_NEXT_HINT"
  },
  {
    "agentName": "ControllerAgent",
    "action": "build_dynamic_agent_plan",
    "status": "SUCCESS",
    "outputSummary": "CodeEvaluationAgent -> RetrievalAgent -> AnalysisTutorAgent"
  },
  {
    "agentName": "CodeEvaluationAgent",
    "action": "run_code_and_verify_test_cases",
    "status": "SUCCESS",
    "outputSummary": "status=COMPILE_ERROR, score=0"
  },
  {
    "agentName": "RetrievalAgent",
    "action": "retrieve_knowledge_and_recommend_tasks",
    "status": "SUCCESS",
    "outputSummary": "retrieved=5"
  },
  {
    "agentName": "AnalysisTutorAgent",
    "action": "analyze_and_generate_guided_response",
    "status": "SUCCESS",
    "outputSummary": "hintLevel=2, showCode=False"
  }
]
```

## 四、禁用模型 Key 后的验证

### 1. 独立 AI 助教服务无 Key

验证方式：复制一份临时 `ai-tutor-service` 到工作区，不复制 `.env`，设置：

```text
LLM_MODE=real
LLM_API_KEY=
```

结果：

```json
{
  "envLLMMode": "real",
  "hasApiKey": false,
  "effectiveLLMMode": "mock",
  "health": {
    "data": {
      "llmMode": "mock"
    }
  }
}
```

结论：无 Key 时 `ai-tutor-service` 不会继续调 OpenAI，而是降级到 `MockLLMService`。

### 2. 业务后端 AnalysisTutorAgent 无 Key

验证方式：清空 `LLM_API_KEY` 和 `OPENAI_API_KEY` 后，直接运行业务后端多 Agent 链路。

结果：

```json
{
  "envLLMMode": "real",
  "hasLLMApiKey": false,
  "hasOpenAIKey": false,
  "intent": "ASK_KNOWLEDGE",
  "agentPlan": [
    "RetrievalAgent",
    "AnalysisTutorAgent"
  ],
  "agentTrace": [
    "InteractionAgent",
    "ControllerAgent",
    "RetrievalAgent",
    "AnalysisTutorAgent"
  ]
}
```

结论：`AnalysisTutorAgent` 没有因为无 Key 报错，因为它根本没有读取或调用模型 Key。

## 五、最终分类

| 模块 | 分类 | 状态 |
|---|---|---|
| InteractionAgent | 规则型 Agent | 已接入，真实执行 |
| ControllerAgent | 规则型/主控调度 Agent | 已接入，真实执行，按 intent 动态路由 |
| CodeEvaluationAgent | 工具调用型 Agent | 已接入，真实调用 Java 测评服务 |
| RetrievalAgent | 本地检索型 Agent | 已接入，使用内置知识库相似度检索 |
| AnalysisTutorAgent | 规则型/模板型 Agent | 已接入，但不是大模型 Agent |
| ai-tutor-service DiagnosisAgent | 真实大模型 Agent / Mock Agent | 当前运行 real；无 Key 降级 mock |
| ai-tutor-service HintAgent | 真实大模型 Agent / Mock Agent | 当前运行 real；无 Key 降级 mock |
| ai-tutor-service ChatAgent | 真实大模型 Agent / Mock Agent | 当前运行 real；无 Key 降级 mock |
| ai-tutor-service ReviewAgent | 真实大模型 Agent / Mock Agent | 当前运行 real；无 Key 降级 mock |
| 前端 AgentDemo | 仅前端展示 | 使用后端返回 trace，不是自己写死 trace |

## 六、答辩时建议的准确说法

可以说：

> 我们的系统已经实现了一个后端多 Agent 协作流程。学生请求先由 InteractionAgent 识别意图，再由 ControllerAgent 动态决定执行路径。涉及代码问题时会调用 CodeEvaluationAgent，由它真实请求 Java 测评服务；然后 RetrievalAgent 从本地知识库检索相关知识点；最后 AnalysisTutorAgent 根据测评结果、知识点和提示等级生成分层辅导。独立 AI 助教服务当前配置为 real 模式，会读取 LLM_API_KEY 调用 OpenAI 兼容接口；如果没有 Key，会自动降级到 MockLLMService。因此我们不会把无 Key 的结果说成真实大模型生成。

不建议说：

> AnalysisTutorAgent 当前每次都直接调用 OpenAI。

因为这与当前代码不符。

## 七、原始证据文件

本次验证生成的原始文件：

- `docs/evidence/agent-real-execution-20260729/00-health.json`
- `docs/evidence/agent-real-execution-20260729/01-error-code-flow.json`
- `docs/evidence/agent-real-execution-20260729/02-knowledge-only-flow.json`
- `docs/evidence/agent-real-execution-20260729/03-next-hint-flow.json`
- `docs/evidence/agent-real-execution-20260729/04-direct-ai-diagnose-real-mode.json`
- `docs/evidence/agent-real-execution-20260729/05-ai-no-key-mode.json`
- `docs/evidence/agent-real-execution-20260729/06-backend-analysis-agent-no-key.json`
