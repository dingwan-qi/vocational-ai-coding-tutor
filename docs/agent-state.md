# AgentState共享状态

多Agent通过统一AgentState通信。每个Agent只修改自己负责的字段，主控调度Agent负责保存和汇总。

```json
{
  "sessionId": "",
  "studentId": "",
  "intent": "",
  "task": {},
  "submission": {},
  "codeVersion": 1,
  "dialogHistory": [],
  "currentHintLevel": 0,
  "evaluationResult": {},
  "retrievedKnowledge": [],
  "studentProfile": {},
  "agentPlan": [],
  "agentTrace": [],
  "retryCount": 0,
  "finalResponse": {}
}
```

## 字段归属

- 交互Agent：`intent`、`dialogHistory`、`currentHintLevel`、`codeVersion`
- 主控调度Agent：`agentPlan`、`retryCount`
- 代码评测Agent：`evaluationResult`、`internalVerification`
- 检索Agent：`retrievedKnowledge`、`studentProfile.recommendations`
- 分析与辅导Agent：`finalResponse`

## 执行轨迹

每个Agent执行后都会追加一条`agentTrace`：

```json
{
  "traceId": "",
  "agentName": "",
  "action": "",
  "status": "SUCCESS",
  "startedAt": "",
  "finishedAt": "",
  "durationMs": 0,
  "inputSummary": "",
  "outputSummary": "",
  "retryCount": 0,
  "errorMessage": null
}
```
