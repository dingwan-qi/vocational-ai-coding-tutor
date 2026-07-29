# 多Agent架构说明

项目名称：面向职业教育的编程智能评测与个性化AI助教系统

本项目升级为“四个业务Agent + 一个主控调度Agent”的多Agent架构。各Agent不是简单改名，而是具有独立输入输出、职责边界、状态修改范围和执行轨迹。

## Agent组成

1. 交互Agent：识别学生意图，整理自然语言、当前题目、代码版本和对话历史。
2. 主控调度Agent：根据意图动态生成执行计划，决定是否调用代码评测、检索和分析辅导。
3. 代码评测Agent：调用综合测评服务，运行测试点，捕获编译、运行、超时和逻辑错误，并在后台验证候选修复。
4. 检索Agent：从本地RAG知识库检索知识点、相似错误案例和推荐练习依据。
5. 分析与辅导Agent：综合测评结果、检索依据和学生画像，生成分层提示、追问、复盘和学习建议。

## 动态路由

知识提问路径：

```text
交互Agent -> 主控调度Agent -> 检索Agent -> 分析与辅导Agent
```

代码调试路径：

```text
交互Agent -> 主控调度Agent -> 代码评测Agent -> 检索Agent -> 分析与辅导Agent
```

推荐练习路径：

```text
交互Agent -> 主控调度Agent -> 检索Agent -> 分析与辅导Agent
```

主控调度Agent不是固定顺序调用。它会根据Intent决定是否跳过代码评测。例如学生只是问“Python if为什么要写冒号”，系统不会运行代码；学生提交代码请求提示时，必须先经过代码评测Agent。

## 已落地代码

- Agent状态模型：`backend/app/agents/models.py`
- 主控调度器：`backend/app/agents/orchestrator.py`
- 五个Agent实现：`backend/app/agents/*_agent.py`
- 本地RAG知识库：`backend/app/agents/knowledge_base.py`
- Agent接口：`backend/app/routers/agents.py`
- 前端轨迹展示页：`frontend/src/pages/AgentDemo/index.tsx`
