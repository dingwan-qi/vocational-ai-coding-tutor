# 答辩可能问题

## 1. 为什么这是多Agent，不是普通模块？
因为系统有InteractionAgent、ControllerAgent、CodeEvaluationAgent、RetrievalAgent、AnalysisTutorAgent，并通过/api/agents/process返回真实AgentTrace。

## 2. 大模型是否负责判题？
不是。代码是否通过由Java测评服务真实运行测试点决定，大模型只负责诊断解释和辅导输出。

## 3. OpenAI API是否真实配置？
AI助教服务/health返回llmMode=real，说明本地演示环境配置了Key。代码中也保留了无Key时自动mock的降级逻辑。

## 4. 隐藏测试点如何保护？
学生端结果页对隐藏用例只显示隐藏标记，不返回输入、预期输出和实际输出。

## 5. 教师端是否完整实现？
教师分析接口存在，但前端正式教师端页面未发现。正式汇报中应表述为教师分析接口已具备，页面可后续接入。
