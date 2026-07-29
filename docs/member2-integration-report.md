# 成员二综合智能测评与代码评测Agent整合报告

检查时间：2026-07-29
本地项目路径：`C:\Users\lnovo\Desktop\vocational-ai-coding-tutor`
当前本地分支：`integration/member2-evaluation-agent-20260729-093731`
远程成员二分支：`origin/feature/evaluation-engine`
远程最新提交：`3f93af9 feat: 完善综合测评多测试点功能`

## 1. 本次整合范围

本次只整合成员二相关的 `evaluation-service/`，没有覆盖其他成员目录。整合前已创建本地备份分支，并创建了成员二目录备份：

- 备份分支：`backup/before-member2-20260729-093731`
- 备份目录：`evaluation-service_backup_before_member2_20260729-093922`

说明：备份目录中 `.gradle` 构建缓存有少量 lock 文件被运行中的 Gradle 占用，源码和配置文件已备份。

## 2. 合入的成员二文件

来自成员二远程最新提交的主要内容：

- `evaluation-service/build.gradle`
- `evaluation-service/gradlew`
- `evaluation-service/gradlew.bat`
- `evaluation-service/src/main/java/.../controller/EvaluationController.java`
- `evaluation-service/src/main/java/.../service/EvaluationService.java`
- `evaluation-service/src/main/java/.../evaluator/JavaEvaluator.java`
- `evaluation-service/src/main/java/.../evaluator/PythonEvaluator.java`
- `evaluation-service/src/main/java/.../evaluator/SqlEvaluator.java`
- `evaluation-service/src/main/java/.../execution/ProcessRunner.java`
- `evaluation-service/src/main/java/.../execution/SourceSecurityValidator.java`
- `evaluation-service/src/main/java/.../execution/TempDirectory.java`
- `evaluation-service/src/main/java/.../execution/TestCaseScoring.java`
- `evaluation-service/src/main/java/.../execution/WrongAnswerClassifier.java`
- `evaluation-service/src/test/java/.../EvaluatorRegressionTest.java`
- `evaluation-service/examples/*.json`
- `evaluation-service/README-OJ-ENHANCED.md`
- `evaluation-service/TEST-POINTS.md`

## 3. 本地额外修复

为适配小组统一接口规范和演示要求，本地在成员二模块内做了少量兼容修复：

1. `EvaluationRequest.TestCase` 增加 `caseId`，兼容旧字段 `testCaseId`。
2. `EvaluationResult.TestCaseResult` 返回正式字段 `caseId`。
3. `EvaluationResult.TestCaseResult` 返回正式字段 `isHidden`。
4. Java/Python/SQL 三个 evaluator 均把请求中的 `caseId` 传递到结果。
5. 部分测试点通过时统一返回 `PARTIAL_ACCEPTED`。
6. 更新成员二回归测试断言，使其符合 `PARTIAL_ACCEPTED` 规范。

未发生手工冲突文件。保留了项目原有后端、前端、AI 服务和演示数据。

## 4. 成员二模块真实能力核对

### Java 测评

已验证：

- 使用真实 `javac` 编译。
- 使用独立 JVM 子进程运行学生代码。
- 支持多个测试点继续执行。
- 捕获编译错误。
- 捕获运行时异常。
- 捕获超时。
- 比较实际输出和预期输出。
- 支持部分通过和按测试点计分。
- 支持隐藏测试点脱敏。

真实接口测试覆盖：

- `java_correct`
- `java_compile_error`
- `java_runtime_error`
- `java_array_oob`
- `java_wrong_answer`
- `java_timeout`
- `java_partial`
- `java_hidden_failure_safe`

### Python 测评

已验证：

- 使用真实 `py_compile` 做语法检查。
- 使用独立子进程运行学生代码。
- 支持全部测试点继续执行。
- 捕获语法错误。
- 捕获运行时错误。
- 捕获超时。
- 支持危险模块检查。
- 支持部分通过和按测试点计分。
- 支持隐藏测试点脱敏。

真实接口测试覆盖：

- `python_correct`
- `python_syntax_error`
- `python_runtime_error`
- `python_wrong_answer`
- `python_timeout`
- `python_partial`
- `python_dangerous_module`
- `python_hidden_failure_safe`

### SQL 测评

已验证：

- 使用 H2 内存数据库。
- 每个测试点独立初始化数据。
- 支持多数据集测试。
- 支持空结果。
- 支持排序结果比较。
- 支持部分通过和按测试点计分。
- 支持隐藏测试点脱敏。

真实接口测试覆盖：

- `sql_correct`
- `sql_syntax_error`
- `sql_where_wrong`
- `sql_empty_result`
- `sql_multi_dataset`
- `sql_order_wrong`
- `sql_hidden_failure_safe`

## 5. 统一接口字段

请求侧正式字段：

```json
{
  "caseId": "case_001",
  "input": "5",
  "expectedOutput": "15",
  "score": 20,
  "isHidden": false
}
```

兼容字段：

- `sourceCode` / `code`
- `timeLimit` / `timeLimitMs`
- `memoryLimit` / `memoryLimitMb`
- `caseId` / `testCaseId`
- `score` / `points` / `weight`
- `isHidden` / `hidden`

响应侧优先返回统一字段：

- `evaluationStatus`
- `possibleErrorType`
- `score`
- `passedCount`
- `totalCount`
- `testCaseResults`
- `caseId`
- `isHidden`

隐藏测试点不返回：

- `input`
- `expectedOutput`
- `actualOutput`
- `stderr`

## 6. 构建与测试结果

成员二 Gradle 测试：

```text
.\gradlew.bat test --no-daemon
BUILD SUCCESSFUL
```

成员二 Gradle 构建：

```text
.\gradlew.bat build --no-daemon
BUILD SUCCESSFUL
```

成员二服务健康检查：

```text
GET http://127.0.0.1:8002/api/evaluations/health
HTTP 200
service = member2-code-evaluation
status = UP
port = 8002
```

接口级真实评测：

```text
23 / 23 passed
```

原始证据目录：

`docs/evidence/member2-integration-20260729`

## 7. CodeEvaluationAgent 接入情况

后端代码位置：

`backend/app/agents/evaluation_agent.py`

当前主控工作流：

```text
InteractionAgent
-> ControllerAgent
-> CodeEvaluationAgent
-> RetrievalAgent
-> AnalysisTutorAgent
```

`CodeEvaluationAgent` 实际调用：

- 工具服务：成员二 `evaluation-service`
- 接口：`POST /api/evaluations`
- 地址来自业务后端配置：`EVALUATION_SERVICE_URL`

Agent 阶段 trace 已包含：

- `VALIDATE_REQUEST`
- `SELECT_EVALUATOR`
- `RUN_EVALUATION`
- `CLASSIFY_ERROR`
- `GENERATE_CANDIDATE_FIX`
- `VERIFY_CANDIDATE_FIX`
- `NORMALIZE_RESULT`

真实 Agent 流程验证结果：

```text
evaluationStatus = COMPILE_ERROR
candidateFixGenerated = true
verifiedStatus = ACCEPTED
candidateFixReturnedToStudent = false
```

说明：候选修复确实重新提交给成员二真实测评服务验证，验证通过后才标记为 `ACCEPTED`。

## 8. 大模型调用情况

必须如实说明：

- `CodeEvaluationAgent` 当前没有直接调用真实大模型。
- 当前候选修复生成方式是 `deterministic_rule`，即内部规则生成。
- 真实大模型调用存在于独立的 `ai-tutor-service`，由 AI 助教模块负责。
- 本次没有把 Mock 或规则结果写成真实大模型输出。

因此，成员二答辩时不能说：

```text
CodeEvaluationAgent 当前直接调用 OpenAI 生成候选修复代码。
```

可以说：

```text
CodeEvaluationAgent 负责调用真实代码测评服务，并对候选修复进行真实重新评测验证；当前候选修复生成是规则型，后续可接入 AI 服务生成更复杂的修复思路。
```

## 9. 仍需谨慎说明的内容

以下内容当前不应夸大：

1. 当前 Java/Python 执行仍是本机子进程，不是生产级 Docker 沙箱。
2. Windows 下进程树强杀和资源限制能力有限，已做超时和内存参数，但正式部署仍建议容器隔离。
3. `CodeEvaluationAgent` 没有直接调用大模型，候选修复为规则型。
4. SQL 使用 H2 内存数据库，不是 MySQL/PostgreSQL 真库。
5. pytest 在当前桌面环境启动会卡住，但直接执行 `backend/tests/test_agents.py` 中 5 个测试函数全部通过。

## 10. 成员二一口径分工

建议写为：

```text
成员二：负责代码评测Agent与综合智能测评服务，实现Java、Python和SQL代码执行、多测试点评测、错误识别、隐藏测试点保护、候选修复内部生成与真实自动验证。
```

如果老师问大模型：

```text
代码是否正确以真实测评服务结果为准；候选修复必须重新执行测试验证。当前成员二Agent侧候选修复是规则型，真实大模型能力由AI助教服务承担，不能把规则结果说成OpenAI生成。
```
