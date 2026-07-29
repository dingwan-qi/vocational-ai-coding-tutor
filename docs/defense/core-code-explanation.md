# 核心代码总讲解文档

## 完整主流程

学生在前端输入代码和问题 → InteractionAgent识别意图 → ControllerAgent生成执行计划 → CodeEvaluationAgent调用评测服务 → RetrievalAgent检索知识 → AnalysisTutorAgent或 AI 助教服务生成提示 → 后端返回 agentTrace 和最终结果 → 前端展示测评、知识点和 AI 提示。

## 1. 前端输入代码和问题

对应文件：`frontend/src/pages/Editor/index.tsx`、`frontend/src/pages/AgentDemo/index.tsx`、`frontend/src/services/submissions.ts`、`frontend/src/services/agents.ts`。

核心函数：`handleRun`、`handleSubmit`、`runAgentDemo`。

请求字段：`studentId`、`taskId`、`taskType`、`language`、`sourceCode`、`submitType`，多Agent流程还会传 `message`、`task`、`submission`、`currentHintLevel`。

出错处理：前端 `request.ts` 会把后端错误、超时、网络异常统一转成 ApiError。

## 2. InteractionAgent 识别意图

对应文件：`backend/app/agents/interaction_agent.py`。

对应类：`InteractionAgent`。

函数：`_run(state)`。

处理方式：关键词规则，不调用大模型。支持 `DEBUG_CODE`、`ASK_KNOWLEDGE`、`REQUEST_HINT`、`REQUEST_NEXT_HINT`、`EXPLAIN_ERROR`、`REVIEW_LEARNING`、`RECOMMEND_TASK`。

下一步：把 `state.intent` 交给 ControllerAgent。

## 3. ControllerAgent 生成执行计划

对应文件：`backend/app/agents/controller_agent.py`。

核心函数：`_run(state)`。

输出字段：`state.agentPlan`。

规则：调试/解释/提示走评测、检索、分析；知识提问跳过评测；下一层提示如果有代码也走评测。

出错处理：继承 BaseAgent，失败后记录 Trace 并降级。

## 4. CodeEvaluationAgent 调用测评服务

对应文件：`backend/app/agents/evaluation_agent.py`、`backend/app/services/client_service.py`、`evaluation-service/.../EvaluationController.java`。

请求字段：`submissionId`、`taskId`、`taskType`、`language`、`sourceCode/code`、`timeLimit`、`memoryLimit`、`testCases`。

响应字段：`evaluationStatus`、`score`、`passedCount`、`totalCount`、`possibleErrorType`、`errorMessage`、`testCaseResults`。

下一步：测评结果写入 `state.evaluationResult`，供 RetrievalAgent 和 AnalysisTutorAgent 使用。

## 5. Java/Python/SQL 真实评测

对应文件：`EvaluationService.java`、`JavaEvaluator.java`、`PythonEvaluator.java`、`SqlEvaluator.java`。

Java：先 `javac` 编译，再用 `java` 逐测试点运行。

Python：先 `py_compile`，再用 safe runner 逐测试点运行。

SQL：每个测试点创建 H2 内存数据库，执行初始化脚本和学生 SQL。

出错处理：编译错误、运行错误、超时、内存错误、答案错误分别返回不同状态。

## 6. RetrievalAgent 检索知识

对应文件：`backend/app/agents/retrieval_agent.py`、`backend/app/agents/knowledge_base.py`。

请求字段来源：学生消息、题目、错误状态、错误类型、实际输出、预期输出、代码片段。

响应字段：`knowledgeId`、`title`、`topic`、`content`、`source`、`similarity`。

下一步：写入 `state.retrievedKnowledge`，交给 AnalysisTutorAgent。

## 7. AnalysisTutorAgent 生成提示

对应文件：`backend/app/agents/analysis_agent.py`。

输入：`evaluationResult`、`retrievedKnowledge`、`currentHintLevel`、`internalVerification`。

输出：`diagnosis`、`hint`、`guidingQuestion`、`retrievalBasis`、`internalVerification`、`nextSuggestion`、`hintLevel`、`shouldShowCode`。

控制：`hintLevel < 5` 时不展示完整参考代码。

## 8. 独立 AI 助教服务

对应文件：`ai-tutor-service/app/services/llm_service.py`。

真实模型条件：`LLM_MODE=real` 且 `LLM_API_KEY` 已配置。

无 Key 降级：`effective_llm_mode` 返回 mock，调用 `MockLLMService`。

接口：`/api/ai/diagnose`、`/api/ai/hint`、`/api/ai/chat`、`/api/ai/review`。

## 9. 后端返回 agentTrace

对应文件：`backend/app/agents/base.py`、`backend/app/agents/orchestrator.py`、`backend/app/routers/agents.py`。

Trace字段：`traceId`、`agentName`、`action`、`status`、`durationMs`、`inputSummary`、`outputSummary`、`retryCount`、`errorMessage`。

前端展示：`frontend/src/pages/AgentDemo/index.tsx` 从响应的 `agentTrace` 渲染，不是前端硬编码。

## 10. 出错后怎么办

- 某个 Agent 异常：BaseAgent 记录 FAILED/DEGRADED，并调用 fallback。
- 测评服务不可用：ServiceClient 返回 `SYSTEM_ERROR`。
- AI 服务不可用：返回保守 AI 提示或 Mock 结果。
- 前端请求失败：request.ts 抛出统一错误并提示用户。
