# Agent接口说明

所有接口统一返回：

```json
{
  "code": 200,
  "message": "success",
  "data": {},
  "timestamp": "2026-07-28T17:00:00"
}
```

## GET /api/agents/health

检查多Agent系统是否可用，返回Agent列表和状态图说明。

## POST /api/agents/sessions

创建Agent会话。

请求字段：

- `studentId`：学生ID
- `task`：当前题目快照
- `submission`：当前提交快照

## GET /api/agents/sessions/{sessionId}

查看完整AgentState。

## GET /api/agents/sessions/{sessionId}/trace

查看执行轨迹，包含每个Agent的开始时间、结束时间、耗时、输入摘要、输出摘要、重试次数和错误信息。

## POST /api/agents/process

执行一次完整多Agent流程。

核心请求字段：

- `studentId`
- `message`
- `task`
- `submission.sourceCode`
- `currentHintLevel`
- `studentProfile`

核心返回字段：

- `session`
- `intent`
- `agentPlan`
- `agentTrace`
- `evaluationResult`
- `retrievedKnowledge`
- `aiHint`
- `nextSuggestion`
- `finalResponse`

## POST /api/agents/sessions/{sessionId}/continue

在已有会话上继续追问或继续提交。

## POST /api/agents/sessions/{sessionId}/reset

重置当前Agent会话。
