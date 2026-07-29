# 成员二代码评测Agent答辩说明

## 1. 普通测评服务和代码评测Agent的区别

普通测评服务是工具服务，负责执行代码、运行测试点、计算分数并返回结果。

代码评测Agent是调度和判断层，负责：

- 接收主控 Agent 传入的学生任务和代码。
- 判断语言和任务类型。
- 调用成员二真实测评服务。
- 把测评响应转成主控工作流可用的结构。
- 分类错误类型。
- 生成内部候选修复。
- 把候选修复重新交给真实测评服务验证。
- 记录完整 AgentTrace。

一句话：

```text
测评服务负责“跑代码”，代码评测Agent负责“决定怎么跑、如何理解结果、如何继续流转”。
```

## 2. CodeEvaluationAgent 调用了哪些工具

当前调用的真实工具：

- 成员二 Spring Boot 测评服务
- `POST /api/evaluations`
- Java evaluator：`javac` + 独立 JVM 子进程
- Python evaluator：`py_compile` + 独立 Python 子进程
- SQL evaluator：H2 内存数据库

当前没有直接调用 OpenAI 或其他大模型。

## 3. 为什么候选修复必须重新执行

大模型或规则生成的候选修复都只能算“猜测”，不能直接认为正确。

本项目的原则是：

```text
只有真实测评服务返回 ACCEPTED，候选修复才算验证通过。
```

当前真实验证结果示例：

```json
{
  "candidateFixGenerated": true,
  "candidateFixReturnedToStudent": false,
  "verifiedStatus": "ACCEPTED",
  "verifiedScore": 100
}
```

这说明候选修复不是直接给学生，而是先内部验证。

## 4. 如何避免大模型幻觉

项目采用两层约束：

1. 代码正确性由真实测评服务决定，不由大模型判断。
2. 候选修复默认不返回给低提示等级学生。

当前 CodeEvaluationAgent 阶段 trace 中明确记录：

```json
{
  "stage": "GENERATE_CANDIDATE_FIX",
  "data": {
    "generator": "deterministic_rule",
    "llmUsed": false
  }
}
```

这表示当前没有把规则结果冒充成大模型结果。

## 5. 如何隐藏测试点

隐藏测试点保留状态、得分和是否隐藏字段，但不返回敏感内容。

隐藏字段包括：

- 输入
- 预期输出
- 实际输出
- stderr 错误细节

真实接口测试中 `hiddenSafe=true`，说明隐藏测试点没有泄露。

## 6. 如何限制不安全代码

成员二测评服务目前具备：

- 超时限制
- Java 内存参数限制
- Python 资源限制尝试
- 临时目录隔离
- 执行后清理
- Python/Java 危险 API 检查
- H2 内存数据库隔离

需要如实说明：

```text
当前本地演示环境不是生产级沙箱；正式部署应使用 Docker 或更严格的隔离 runner。
```

## 7. Agent 失败时如何降级

如果成员二测评服务不可用，业务后端 `service_client.call_evaluation()` 会返回：

```json
{
  "evaluationStatus": "SYSTEM_ERROR",
  "score": 0,
  "passedCount": 0,
  "totalCount": 0
}
```

这样主控流程仍能继续交给后续 Agent 做错误提示，但不会伪造通过结果。

## 8. 成员二具体完成了什么

成员二当前可以展示的真实功能：

- Java 真实编译和运行。
- Python 真实语法检查和运行。
- SQL 多数据集评测。
- 多测试点评分。
- 隐藏测试点保护。
- 部分通过返回 `PARTIAL_ACCEPTED`。
- 错误类型返回 `possibleErrorType`。
- 代码评测Agent调用真实测评服务。
- 候选修复重新提交测评服务验证。
- AgentTrace 展示完整执行阶段。

## 9. 答辩推荐说法

```text
成员二负责代码评测Agent和综合智能测评服务。综合测评服务是真实执行工具，支持Java、Python和SQL的多测试点评测；代码评测Agent位于业务后端，负责调用测评服务、归一化结果、记录执行轨迹，并对候选修复进行真实重新评测。我们没有让大模型直接判断代码正确性，所有通过结论都以真实测评结果为准。
```

## 10. 不推荐说法

不要说：

```text
CodeEvaluationAgent 当前直接调用 OpenAI 自动生成并验证所有修复代码。
```

因为当前代码中，`CodeEvaluationAgent` 候选修复是规则生成，不是 OpenAI 生成。
