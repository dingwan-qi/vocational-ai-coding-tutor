# 成员五：检索Agent、RAG知识库与推荐讲解文档

## 1. 该成员负责什么

成员五负责“根据学生情况找知识点和推荐练习”。这一部分包括本地知识库检索、学习画像、推荐题目和教师分析。答辩要说明当前是本地检索和 SQLite 动态计算，不是完整向量数据库 RAG。

## 2. 该成员需要重点掌握的目录

- `backend/app/agents/retrieval_agent.py`：多Agent链路中的检索Agent。
- `backend/app/agents/knowledge_base.py`：本地知识库和相似度检索函数。
- `backend/app/routers/profiles.py`：业务后端画像和推荐接口。
- `tools/mock-member5-service/app_dynamic.py`：当前本地运行的成员五动态服务，读取 `demo.db` 计算画像、推荐和教师分析。
- `tools/mock-member5-service/app.py`：简单 Mock 版本。
- `docs/member5/`：成员五知识点、题库、推荐和画像规范文档及数据。

## 3. 文件逐项解释

### `backend/app/agents/retrieval_agent.py`

文件用途：根据学生问题、题目、测评结果和代码构造检索 query，调用本地知识库检索。

核心函数：`build_query` 把 message、title、description、evaluationStatus、possibleErrorType、errorMessage、actualOutput、expectedOutput、sourceCode 拼成查询文本。

调用谁：`knowledge_base.retrieve`，必要时还通过 `service_client` 获取画像和推荐。

是否向量RAG：不是，是本地关键词/余弦相似度检索。

### `backend/app/agents/knowledge_base.py`

文件用途：保存 `KNOWLEDGE_ITEMS` 和检索算法。

核心逻辑：`tokenize` 分词 → 对 query 和知识项计算 Counter → 点积/范数得到余弦相似度 → keyword bonus 增强关键词命中 → level bonus 增强当前学生等级 → 返回 topN。

答辩一句话：这是轻量本地 RAG 原型，不是向量数据库。

### `backend/app/routers/profiles.py`

文件用途：业务后端画像和推荐接口。画像会根据本地 submissions 和 evaluation_results 计算提交次数、通过数、通过率、平均分、知识点掌握情况和能力维度；推荐会调用成员五服务后统一字段。

### `tools/mock-member5-service/app_dynamic.py`

文件用途：本地集成演示中的成员五服务。它读取 `demo.db`，动态计算 `overallLevel`、`overallScore`、`weakKnowledgePoints`、`masteredKnowledgePoints`、推荐任务和教师分析。

是否Mock：不是完全静态 Mock，但仍是本地演示服务，不是生产级推荐系统。

### `docs/member5/data/v1.0.0/*.json`

文件用途：知识点和题库标准数据草案，包含 `difficulty`、`knowledgePoints`、`testCases`、`priority` 等字段。

## 4. 核心代码逐段解释

`retrieve` 的相似度不是调用嵌入模型，而是把文本分词后计算词频余弦相似度。`keyword_bonus` 让明确出现的关键词更容易命中，`level_bonus` 让符合学生水平的知识点排序更靠前。

`RetrievalAgent._run` 会把检索结果写入 `state.retrievedKnowledge`。AnalysisTutorAgent 后续会读取这些知识点生成提示。

`app_dynamic.py build_profile` 会从 SQLite 读取学生提交和测评结果，计算平均分、通过率、弱知识点和掌握知识点。

`recommend_tasks` 会把学生弱知识点和题库知识点做交集，优先推荐薄弱知识点相关题目，并用 `priority` 表示推荐顺序。

## 5. 本成员模块运行流程

多Agent调试：测评结果产生错误类型 → RetrievalAgent 构造 query → 本地知识库检索相关知识点 → AnalysisTutorAgent 使用检索结果生成提示。

画像推荐：前端打开学习画像 → 业务后端 `/api/profiles/{student_id}` → 读取本地提交记录计算画像 → 可调用成员五服务补充 → 返回前端展示。

## 6. 本成员答辩演示内容

演示页面：学习画像、资源中心、多Agent演示页里的 RAG 检索结果。

展示接口：`GET /api/profiles/{student_id}`、`GET /api/recommendations/{student_id}`、`GET /api/teacher/analysis`。

建议讲法：当前实现已经能根据提交记录动态计算画像和推荐，但检索部分是轻量本地 RAG 原型，还没有接入向量数据库。

错误时解释：如果推荐为空，通常是该学生没有提交记录或题库知识点和弱知识点匹配度低。

## 7. 当前真实实现情况

- 已实现：本地知识检索、画像计算、推荐排序、教师分析演示接口。
- 本地检索：`KNOWLEDGE_ITEMS` + 词频相似度。
- 工具调用：RetrievalAgent 可调用成员五服务获取画像/推荐。
- 动态服务：`app_dynamic.py` 读取 SQLite，不是完全静态 Mock。
- Mock：`app.py` 和 docs/member5/mock 是静态占位。
- 待完善：向量数据库、嵌入模型、真实相似错题库、生产级教师端。

## 8. 本成员最可能被问的问题

1. 问：这是完整向量 RAG 吗？答：不是，是轻量本地检索原型。
2. 问：知识库在哪里？答：后端 `knowledge_base.py` 的 `KNOWLEDGE_ITEMS` 和 `docs/member5` 的 JSON 数据。
3. 问：相似度怎么算？答：分词后用词频余弦相似度，加关键词和学生水平 bonus。
4. 问：RetrievalAgent 输入是什么？答：学生问题、题目、测评结果、错误信息和代码片段。
5. 问：检索结果给谁用？答：给 AnalysisTutorAgent 生成提示。
6. 问：画像是否真实计算？答：业务后端和 app_dynamic 会根据 SQLite 提交记录动态计算。
7. 问：推荐是否真实运行？答：本地演示服务会根据弱知识点和题库做规则推荐。
8. 问：priority 是什么？答：推荐顺序，1 最高。
9. 问：difficulty 有哪些值？答：`basic`、`practice`、`advanced`。
10. 问：哪些不能夸大？答：不能说已经接入向量数据库或完整生产教师端。

## 当前真实实现状态总览

- 业务后端：FastAPI + SQLModel，当前本地健康检查 8090 在线，数据库模式为 SQLite 演示库。
- 多Agent后端：真实返回 `agentTrace`，但 InteractionAgent、ControllerAgent、AnalysisTutorAgent 均为本地规则/模板逻辑。
- 成员一独立 AI 服务：`ai-tutor-service` 当前健康检查显示 `llmMode=real`，项目中已配置模型 Key（文档中已隐藏），会调用 OpenAI 兼容 `/chat/completions`；没有 Key 时按代码会降级到 Mock。
- 成员二测评服务：源码为 Spring Boot 4 + Gradle，支持 Java/Python/SQL 真执行；当前终端未配置 `JAVA_HOME`，本次自动测试未能启动，但项目中已有 2026-07-29 的 23 条接口验证证据。
- 成员五服务：当前 8094 运行的是 `app_dynamic.py`，会读取 `demo.db` 动态计算画像、推荐和教师分析；`app.py` 是更简单的 Mock 占位服务。
- 前端：React + Vite + Monaco Editor；当前 3000 未启动，源码显示运行/提交、AI助教、多Agent演示均走真实后端接口。
