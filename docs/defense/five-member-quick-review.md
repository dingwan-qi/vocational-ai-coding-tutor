# 五人快速背诵版

## 成员一：丁婉淇，分析与辅导Agent

我负责学生提交错误后的 AI 辅导，包括错误诊断、五级分层提示、继续追问和学习复盘。

核心目录：`ai-tutor-service/`、`backend/app/agents/analysis_agent.py`、`backend/app/routers/ai.py`。

核心文件：

- `llm_service.py`：决定调用真实 OpenAI 兼容接口还是 Mock。
- `mock_llm_service.py`：没有 Key 或测试时返回模板化诊断和提示。
- `response_parser.py`：校验 JSON 并控制低等级不展示完整代码。
- `analysis_agent.py`：业务后端规则型分层辅导Agent。
- `submission_service.py`：正式提交后调用 AI 诊断并保存记录。

我的模块被业务后端提交流程和 AI 助教页面调用。独立 AI 服务当前 real 模式会调用真实大模型；业务后端 AnalysisTutorAgent 本身不直接调用大模型。

现场演示：提交错误代码，看 AI 诊断，再进入 AI 助教追问。

最可能被问：

1. 是否真实大模型？AI服务是，后端AnalysisTutorAgent不是。
2. 没Key怎么办？降级Mock。
3. 为什么不直接给代码？hintLevel小于5会强制隐藏。
4. shouldShowCode谁控制？response_parser和analysis_agent。
5. 提示词如何区分任务？按 taskType 加载不同 prompt。

## 成员二：代码评测Agent

我负责判断学生代码是否真正正确，支持 Java、Python、SQL 多测试点真实执行。

核心目录：`evaluation-service/`、`backend/app/agents/evaluation_agent.py`。

核心文件：

- `EvaluationController.java`：测评接口入口。
- `EvaluationService.java`：按语言分发 evaluator。
- `JavaEvaluator.java`：编译和运行 Java。
- `PythonEvaluator.java`：语法检查和运行 Python。
- `SqlEvaluator.java`：用 H2 数据库运行 SQL。

我的模块由业务后端 ServiceClient 调用，返回 evaluationStatus、score、testCaseResults。它不调用大模型，是工具调用型Agent。

现场演示：打开提交结果页或 Swagger，展示多测试点、隐藏测试点和错误分类。

最可能被问：

1. 为什么不能让大模型判分？必须真实运行。
2. Java如何运行？javac编译后运行。
3. Python如何检查语法？py_compile。
4. SQL如何测？H2内存库。
5. 隐藏点是否泄露？不返回输入输出。

## 成员三：主控调度、业务后端与数据库

我负责系统中枢，包括API、数据库、服务调用、多Agent编排和数据保存。

核心目录：`backend/`、`database/`、`scripts/`。

核心文件：

- `orchestrator.py`：串联多个Agent。
- `controller_agent.py`：根据意图生成计划。
- `models.py`：AgentState和AgentTrace。
- `client_service.py`：调用成员一、二、五服务。
- `submission_service.py`：提交、测评、AI诊断完整流程。

我的模块被前端所有页面调用，也调用测评、AI和推荐服务。ControllerAgent是规则型，ServiceClient是工具调用型。

现场演示：`/api/health`、`/api/agents/health`、提交流程和数据库记录。

最可能被问：

1. 谁是主控？ControllerAgent和Orchestrator。
2. AgentTrace哪来的？BaseAgent自动记录。
3. sessionId做什么？关联多轮状态。
4. 数据库保存什么？用户、题目、提交、测评、AI记录。
5. 外部服务失败怎么办？返回降级结构。

## 成员四：交互Agent与学生端前端

我负责学生端页面、代码编辑器、提交交互、测评结果展示、AI提示展示和Agent轨迹可视化。

核心目录：`frontend/`、`backend/app/agents/interaction_agent.py`。

核心文件：

- `request.ts`：统一接口请求。
- `Editor/index.tsx`：Monaco代码编辑器。
- `SubmissionResult/index.tsx`：测评和AI诊断展示。
- `AIAssistant/index.tsx`：AI聊天页面。
- `AgentDemo/index.tsx`：多Agent轨迹演示。

我的模块调用业务后端 `/api`。InteractionAgent是规则型，不调用大模型。AgentDemo示例题预设，但结果来自后端。

现场演示：任务列表、编辑器运行提交、提交结果页、AI助教、多Agent演示。

最可能被问：

1. 编辑器用什么？Monaco。
2. 运行和提交区别？submit触发AI。
3. Trace是否写死？不是。
4. 聊天记录怎么保存？数据库+localStorage。
5. 接口地址怎么配？Axios baseURL `/api`。

## 成员五：检索、画像和推荐

我负责知识点检索、学习画像、推荐题目和教师分析。

核心目录：`backend/app/agents/retrieval_agent.py`、`backend/app/agents/knowledge_base.py`、`tools/mock-member5-service/`、`docs/member5/`。

核心文件：

- `retrieval_agent.py`：构造检索查询。
- `knowledge_base.py`：本地知识库和相似度检索。
- `profiles.py`：业务后端画像/推荐接口。
- `app_dynamic.py`：读取SQLite动态计算画像和推荐。
- `question_bank_phase1_v1.0.0.json`：题库标准数据。

我的模块被多Agent检索流程和学习画像页面调用。当前是本地规则检索和规则推荐，不是向量数据库RAG。

现场演示：学习画像、推荐题目、多Agent检索结果、教师分析接口。

最可能被问：

1. 是向量RAG吗？不是，是本地相似度检索原型。
2. 知识库在哪？knowledge_base.py和JSON。
3. similarity怎么算？词频余弦+bonus。
4. priority是什么？推荐顺序。
5. 画像是否真实？根据SQLite提交记录动态计算。
