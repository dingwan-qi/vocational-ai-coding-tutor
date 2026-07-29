# 最终本地测试报告

生成时间：2026-07-29

## 1. 测试环境

项目路径：`C:\Users\lnovo\Desktop\vocational-ai-coding-tutor`

主要运行环境：

- Python 3.12.4
- Node.js/npm
- Java 17.0.19
- Gradle 9.3.0
- Windows PowerShell

Java 与 Gradle 使用项目一键启动脚本中配置的本地运行时：`C:\Users\lnovo\.codex\.chatgpt-projects\g-p-6a63325d121881919956b6a2116d9a20\java-runtime`

## 2. 业务后端测试

命令：

```powershell
cd C:\Users\lnovo\Desktop\vocational-ai-coding-tutor
$env:PYTHONPATH="backend"
python -m pytest backend/tests
```

结果：`5 passed in 2.53s`

结论：业务后端多Agent相关测试通过。

## 3. AI助教服务测试

命令：

```powershell
cd C:\Users\lnovo\Desktop\vocational-ai-coding-tutor\ai-tutor-service
$env:LLM_MODE="mock"
$env:LLM_API_KEY=""
python -m pytest
```

结果：`19 passed in 2.88s`

结论：AI助教服务 diagnose、hint、chat、review 测试通过。测试时使用 mock 模式，避免消耗真实 API 额度；演示时如果 `.env` 配置 `LLM_MODE=real` 且存在 `LLM_API_KEY`，服务会调用真实 OpenAI 兼容 API。

## 4. Java综合测评服务测试

命令：

```powershell
cd C:\Users\lnovo\Desktop\vocational-ai-coding-tutor\evaluation-service
gradle clean test --no-daemon
```

结果：`BUILD SUCCESSFUL in 26s`

结论：成员二综合测评服务测试通过。

## 5. 前端构建测试

命令：

```powershell
cd C:\Users\lnovo\Desktop\vocational-ai-coding-tutor\frontend
npm.cmd run build
```

结果：`built in 9.04s`

结论：前端 TypeScript 编译和 Vite 打包通过。

## 6. Java测评接口实测

检查地址：

- `GET http://127.0.0.1:8002/api/evaluations/health`
- `POST http://127.0.0.1:8002/api/evaluations`

实测用例：

- 题目：计算 1 到 n 的整数和。
- 错误代码：`range(1, n)`。
- 测试点：公开用例 `10 -> 55`，隐藏用例 `100 -> 5050`。

结果：

```text
evaluationStatus = WRONG_ANSWER
possibleErrorType = LOOP_BOUNDARY_ERROR
score = 0
actualOutput = 45
expectedOutput = 55
testCaseResults = 2
```

结论：Java测评服务真实运行学生代码，能够识别循环边界错误；隐藏测试点只返回通过状态和分数，不泄露输入输出。

## 7. 多Agent流程实测

统一入口：`POST http://127.0.0.1:8090/api/agents/process`

### 流程一：提交错误代码

请求内容：提交 `range(1, n)` 错误代码，并要求先给提示。

真实 `agentTrace`：

```text
InteractionAgent -> ControllerAgent -> CodeEvaluationAgent -> RetrievalAgent -> AnalysisTutorAgent
```

结果：

```text
intent = REQUEST_HINT
evaluationStatus = WRONG_ANSWER
score = 0
```

### 流程二：只询问知识点

请求内容：询问 `range函数为什么不包含右边界`，不提交代码。

真实 `agentTrace`：

```text
InteractionAgent -> ControllerAgent -> RetrievalAgent -> AnalysisTutorAgent
```

结果：知识点提问会跳过 CodeEvaluationAgent，符合动态路由设计。

### 流程三：请求下一层提示

请求内容：提交同一段错误代码，并请求 `next hint`。

真实 `agentTrace`：

```text
InteractionAgent -> ControllerAgent -> CodeEvaluationAgent -> RetrievalAgent -> AnalysisTutorAgent
```

结果：

```text
intent = REQUEST_NEXT_HINT
evaluationStatus = WRONG_ANSWER
hintLevel = 3
```

## 8. 修复项验证

| 修复项 | 验证结果 |
|---|---|
| 前端乱码标签 | 前端构建通过，枚举标签和 Agent 演示数据已恢复中文 |
| AI历史消息乱码 | 后端语法检查通过，消息标题改为“思考问题” |
| 中文意图识别乱码 | 后端语法检查通过，关键词恢复为中文 |
| AI服务 `.env` 覆盖问题 | AI助教测试在 mock 环境变量下通过 |
| 成员二测评整合 | Java测试通过，接口实测可识别 `LOOP_BOUNDARY_ERROR` |

## 9. 测试结论

当前最终整合分支通过业务后端测试、AI助教服务测试、Java综合测评测试和前端构建测试。真实接口验证表明：代码评测服务能够准确运行测试点，多Agent统一入口能够根据请求类型动态调用或跳过 CodeEvaluationAgent。
