# 数据模型讲解文档

## AgentState

| 字段名称 | 数据类型 | 字段含义 | 由谁产生 | 由谁使用 | 是否必填 | 示例值 |
|---|---|---|---|---|---|---|
| sessionId | str | Agent会话ID | AgentState默认生成或前端传入 | Orchestrator、session_store | 否 | agent_session_xxx |
| studentId | str | 学生ID | 前端请求 | 各Agent、画像服务 | 是 | 5 |
| intent | AgentIntent | 学生意图 | InteractionAgent | ControllerAgent | 否 | DEBUG_CODE |
| task | dict | 题目信息 | 前端/数据库 | EvaluationAgent、RetrievalAgent | 否 | title、language |
| submission | dict | 提交信息 | 前端/数据库 | EvaluationAgent、AnalysisAgent | 否 | sourceCode |
| codeVersion | int | 代码版本 | Orchestrator | Trace展示 | 否 | 2 |
| dialogHistory | list | 多轮对话 | 前端/Orchestrator | InteractionAgent、AI | 否 | role/content |
| currentHintLevel | int | 当前提示等级 | 前端/Orchestrator | AnalysisAgent、AI | 否 | 1 |
| evaluationResult | dict | 测评结果 | CodeEvaluationAgent | RetrievalAgent、AnalysisAgent | 否 | ACCEPTED |
| retrievedKnowledge | list | 检索知识点 | RetrievalAgent | AnalysisAgent、前端 | 否 | local-rag://python_range |
| studentProfile | dict | 学生画像 | 前端/成员五服务 | RetrievalAgent、AnalysisAgent | 否 | overallLevel |
| agentPlan | list[str] | 本轮计划 | ControllerAgent | Orchestrator、前端 | 否 | CodeEvaluationAgent -> RetrievalAgent |
| agentTrace | list | 执行轨迹 | BaseAgent | 前端AgentDemo | 否 | SUCCESS |
| finalResponse | dict | 最终回答 | AnalysisTutorAgent | Orchestrator、前端 | 否 | hint |
| internalVerification | dict | 候选修复验证 | CodeEvaluationAgent | AnalysisTutorAgent | 否 | verifiedStatus |

## AgentTrace

| 字段 | 类型 | 含义 | 示例 |
|---|---|---|---|
| traceId | str | 单条轨迹ID | trace_abcd |
| agentName | str | Agent名称 | CodeEvaluationAgent |
| action | str | 执行动作 | run_code_and_verify_test_cases |
| status | str | SUCCESS/FAILED/DEGRADED/SKIPPED | SUCCESS |
| startedAt/finishedAt | str | 开始和结束时间 | 2026-07-29T11:00:00 |
| durationMs | int | 耗时 | 135 |
| inputSummary | str | 输入摘要 | intent=DEBUG_CODE |
| outputSummary | str | 输出摘要 | status=COMPILE_ERROR |
| retryCount | int | 重试次数 | 0 |
| errorMessage | str/null | 错误信息 | 测评服务调用失败 |

## EvaluationRequest

| 字段 | 类型 | 含义 | 由谁产生 | 由谁使用 | 是否必填 | 示例 |
|---|---|---|---|---|---|---|
| submissionId | str | 提交业务ID | 后端 | 测评服务 | 是 | sub_202607... |
| taskId | str | 题目ID | 后端 | 测评服务/记录 | 是 | 8 |
| taskType | str | 任务类型 | 题目 | 测评/AI | 是 | algorithm |
| language | str | 语言 | 题目/前端 | EvaluationService分发 | 是 | python |
| sourceCode/code | str | 学生代码 | 前端 | evaluator | 是 | def solution() |
| timeLimit | int | 时间限制ms | 题目 | ProcessRunner | 否 | 2000 |
| memoryLimit | int | 内存MB | 题目 | evaluator | 否 | 128 |
| testCases | list | 测试点 | 数据库 | evaluator | 是 | caseId/input/expectedOutput |

## EvaluationResult

| 字段 | 类型 | 含义 | 示例 |
|---|---|---|---|
| evaluationStatus | str | 总状态 | ACCEPTED、WRONG_ANSWER、COMPILE_ERROR、RUNTIME_ERROR、PARTIAL_ACCEPTED |
| possibleErrorType | str | 错误分类 | LOOP_LOGIC_ERROR |
| score | int | 总分 | 85 |
| passedCount | int | 通过测试点数 | 5 |
| totalCount | int | 总测试点数 | 6 |
| errorLine | int | 错误行 | 12 |
| errorMessage | str | 错误说明 | 第1个测试用例输出与预期不一致 |
| actualOutput | str | 实际输出 | 45 |
| expectedOutput | str | 预期输出 | 55 |
| testCaseResults | list | 每个测试点结果 | status、score、isHidden |

## TestCase

| 字段 | 类型 | 含义 | 是否必填 | 示例 |
|---|---|---|---|---|
| caseId | str | 测试点业务ID | 否 | public_normal |
| input | str | 标准输入 | 否，SQL可用sqlSetup | 10 |
| expectedOutput | str | 预期输出 | 是 | 55 |
| score | int | 分值，所有测试点合计100 | 否 | 20 |
| isHidden | bool | 是否隐藏 | 是 | true |
| sqlSetup | str | SQL建表初始化 | SQL需要 | CREATE TABLE... |

## KnowledgePoint

字段包括 `knowledgePointId`、`knowledgePointName`、`domain`、`module`、`learningStage`、`description`、`prerequisites`、`commonErrors`、`relatedErrorTypes`、`taskTypes`、`languages`、`enabled`。由成员五数据或数据库产生，被任务、画像、推荐和AI提示使用。

## StudentProfile / AbilityProfile

| 字段 | 类型 | 含义 | 示例 |
|---|---|---|---|
| overallLevel | str | 学生总体水平 | beginner/intermediate/advanced |
| overallScore | int | 总体得分 | 72 |
| knowledgeMastery | list/json | 知识点掌握 | 循环边界 mastery=60 |
| abilityDimensions | list/json | 能力维度 | debugging=80 |
| totalSubmissions | int | 提交次数 | 12 |
| acceptedRate | float | 通过率 | 66.7 |

## AI提示请求和响应

请求字段：`studentId`、`task`、`submission`、`evaluationResult`、`studentProfile`、`context`、`requestedHintLevel/currentHintLevel`。

响应字段：`diagnosis`、`errorType`、`knowledgePoints`、`hint`、`question`、`hintLevel`、`shouldShowCode`、`referenceCode`、`learningSuggestion`。

## 推荐结果

| 字段 | 类型 | 含义 | 示例 |
|---|---|---|---|
| taskId | str/int | 推荐题目ID | 8 |
| title | str | 题目标题 | 学生成绩分析程序 |
| difficulty | str | 难度 | basic/practice/advanced |
| priority | int | 推荐优先级，1最高 | 1 |
| knowledgePoints | list | 关联知识点 | boundary_ge |
| reason | str | 推荐原因 | 针对薄弱知识点 |

## 重点字段解释

- `difficulty`：题目难度，当前统一为 `basic`、`practice`、`advanced`。
- `overallLevel`：学生水平，当前统一为 `beginner`、`intermediate`、`advanced`。
- `priority`：推荐顺序，数字越小越优先。
- `knowledgePoints`：同时传知识点ID和名称，便于跨模块展示和计算。
- `caseId`：测试点ID，方便定位具体测试点。
- `score`：测试点或提交得分，测试点总和应为100。
- `isHidden`：是否隐藏测试点细节。
- `evaluationStatus`：测评总状态。
- `possibleErrorType`：错误分类，由测评服务或规则分类产生。
- `currentHintLevel`：请求时学生当前提示等级。
- `hintLevel`：本次返回提示等级。
- `shouldShowCode`：是否允许展示完整参考代码，低于5级必须为 false。
