# 成员一：分析与辅导Agent讲解文档

## 1. 该成员负责什么

成员一负责“学生错了以后系统怎么辅导”。这一部分不直接执行学生代码，而是把测评结果、题目信息、学生水平和知识点整理成可理解的诊断、提示、追问和复盘。答辩时重点说明：系统目标不是代写答案，而是通过五级提示逐步引导学生自己定位问题。

## 2. 该成员需要重点掌握的目录

- `ai-tutor-service/`：独立 AI 助教微服务，包含诊断、提示、追问、复盘四个接口，可以在 real 模式调用 OpenAI 兼容接口，也可以在没有 Key 时降级 Mock。
- `ai-tutor-service/app/agents/`：DiagnosisAgent、HintAgent、ChatAgent、ReviewAgent 的薄封装，每个 Agent 调用 LLMService，再用 Pydantic 响应模型校验。
- `ai-tutor-service/app/services/`：LLM 调用、Mock 兜底、提示词加载和输出安全校验。
- `ai-tutor-service/app/prompts/`：算法、数据库、前端、后端、综合项目和不同动作的提示词。
- `backend/app/agents/analysis_agent.py`：业务后端多Agent链路中的分析与辅导Agent，是规则/模板型，不直接调用真实大模型。
- `backend/app/routers/ai.py`、`backend/app/services/submission_service.py`：业务后端对前端提供 AI 聊天、诊断记录，并代理调用独立 AI 服务。

## 3. 文件逐项解释

### `backend/app/agents/analysis_agent.py`

文件路径：`backend/app/agents/analysis_agent.py`

所属模块：业务后端多Agent分析与辅导Agent。

文件用途：把测评结果、检索知识点和提示等级转换为最终辅导回复。

它实现的功能：根据 `intent` 选择知识讲解、学习复盘、推荐说明或分层提示；控制 `hintLevel` 和 `shouldShowCode`；低于 5 级时移除 `referenceCode`。

核心类或函数：`AnalysisTutorAgent._run`、`build_hint`、`build_knowledge_answer`、`build_review`、`build_recommendation`。

核心代码流程：读取 `state.currentHintLevel` → 读取 `evaluationResult` 和 `retrievedKnowledge` → 按意图生成 `finalResponse` → 写入 `hintLevel`、`shouldShowCode` → 存回 `state.finalResponse`。

输入是什么：`AgentState`，里面包含意图、测评结果、检索结果、学生画像和内部候选修复验证结果。

输出是什么：`state.finalResponse`，包含诊断、提示、引导问题、检索依据、下一步建议和是否展示代码。

谁调用它：`MultiAgentOrchestrator` 根据 `ControllerAgent` 生成的计划调用。

它调用谁：只调用本文件里的本地函数，不调用 OpenAI。

是否使用Agent：是，作为多Agent链路中的 `AnalysisTutorAgent`。

是否使用大模型：否，业务后端这个 Agent 是规则/模板实现。

是否使用Mock：不是外部 Mock，但属于规则模板输出。

答辩时一句话怎么说：业务后端的 AnalysisTutorAgent 负责把测评和知识检索结果转成学生能理解的分层提示，当前是规则型辅导Agent，不直接请求大模型。

老师可能追问什么：为什么不直接给答案？回答：前四级通过 `shouldShowCode=False` 和移除 `referenceCode` 控制，避免学生直接复制答案。

### `ai-tutor-service/app/core/config.py`

文件用途：读取 AI 服务配置。`load_dotenv(ROOT_DIR / ".env", override=True)` 会加载 `.env`；`LLM_MODE`、`LLM_API_KEY`、`LLM_BASE_URL`、`LLM_MODEL` 从环境变量读取；`effective_llm_mode` 的规则是 `LLM_MODE=real` 且存在 Key 才为 real，否则为 mock。

是否使用大模型：配置层本身不调用模型，但决定是否调用真实模型。

是否使用Mock：没有 Key 或模式不是 real 时切到 mock。

答辩时一句话怎么说：AI 服务不是固定写死，它通过环境变量切换真实模型和 Mock 兜底。

### `ai-tutor-service/app/services/llm_service.py`

文件用途：统一处理真实 LLM 和 Mock LLM。`_complete` 先判断 `settings.effective_llm_mode`；mock 时调用 `MockLLMService`；real 时构造 OpenAI 兼容 Chat Completions 请求，设置 `response_format={"type":"json_object"}`，再解析模型输出。

核心代码流程：拼接任务提示词和动作提示词 → 把 TutorRequest 序列化为 user message → POST 到 `{base_url}/chat/completions` → 解析 `choices[0].message.content` → 用 fallback 结构兜底。

是否使用大模型：是，real 模式调用 OpenAI 兼容接口。

是否使用Mock：是，mock 模式和解析失败 fallback 都会用 Mock 结构兜底。

答辩时一句话怎么说：真实 AI 输出由 LLMService 统一生成，并用 Mock 输出作为异常兜底，保证接口结构稳定。

### `ai-tutor-service/app/services/mock_llm_service.py`

文件用途：没有 Key、接口失败或测试环境下的规则型 AI 输出。它按任务类型生成诊断、五级提示、追问回答和学习复盘。

核心函数：`diagnose`、`hint`、`chat`、`review`、`_reference_code`、`_code_fragment`。

是否使用大模型：否。

是否使用Mock：是，明确是 MockLLMService。

答辩时一句话怎么说：MockLLMService 是降级和测试用的模板服务，不应宣传成真实大模型能力。

### `ai-tutor-service/app/services/response_parser.py`

文件用途：解析模型 JSON，并执行提示安全控制。`enforce_hint_safety` 在 1-3 级删除代码片段，4 级只允许局部片段，5 级才允许完整参考代码。

核心函数：`parse_json_object`、`looks_like_full_code`、`enforce_hint_safety`、`enforce_chat_safety`。

答辩时一句话怎么说：这层是输出防护，防止模型在低等级提示时提前泄露完整答案。

### `ai-tutor-service/app/agents/*.py`

四个 Agent 分别是：

- `DiagnosisAgent`：调用 `LLMService.diagnose`，返回错误诊断。
- `HintAgent`：调用 `LLMService.hint`，返回当前等级提示。
- `ChatAgent`：调用 `LLMService.chat`，支持学生继续追问。
- `ReviewAgent`：调用 `LLMService.review`，生成学习复盘。

## 4. 核心代码逐段解释

`effective_llm_mode` 的关键判断是：只有 `LLM_MODE` 为 `real` 且 `LLM_API_KEY` 非空时才真实调用模型。这样可以避免演示时没 Key 导致接口整体崩溃。

`LLMService._complete` 的关键点是：prompt 由任务类型提示词和动作提示词组成，请求内容是结构化 `TutorRequest`，模型输出必须是 JSON 对象。模型失败时会抛出 `LLMServiceUnavailable`，测试和 mock 模式会走模板服务。

`enforce_hint_safety` 的关键点是：提示等级小于 5 时强制 `shouldShowCode=False`；1-3 级删除 `codeFragment`；4 级只允许很小的局部修改；5 级才允许 `referenceCode`。

## 5. 本成员模块运行流程

学生正式提交代码 → 业务后端保存提交和测评结果 → `SubmissionService.call_ai_diagnose` 构造 AI 请求 → `ai-tutor-service` 的 DiagnosisAgent 调用 LLMService → LLMService 根据配置调用 OpenAI 或 Mock → 返回结构化诊断 → 业务后端保存 AIRecord → 前端展示 AI 分析。

## 6. 本成员答辩演示内容

演示页面：提交结果页和 AI 助教页。

点击内容：提交一段错误代码，查看 AI 智能分析，再进入 AI 对话继续追问。

展示接口：`GET /api/ai/diagnose/{submission_id}`、`POST /api/ai/chat`，也可以打开 AI 服务文档展示 `/api/ai/diagnose`、`/api/ai/hint`、`/api/ai/chat`、`/api/ai/review`。

建议讲法：我的模块负责根据测评结果做分层辅导，一级只给方向，二级讲知识点，三级定位可能错误，四级给局部修改建议，五级才允许参考代码。

错误时解释：如果 AI 服务不可用，业务后端会返回保守提示；如果没有配置 Key，AI 服务会降级到 Mock。

## 7. 当前真实实现情况

- 已实现：诊断、提示、聊天、复盘接口和结构化返回。
- 真实大模型：`ai-tutor-service` 当前配置为 real 且健康检查显示 `llmMode=real`。
- 规则实现：业务后端 `AnalysisTutorAgent` 是规则/模板型。
- Mock：`MockLLMService` 是无 Key 或测试时的降级服务。
- 工具调用：业务提交链路会调用 AI 助教服务。
- 待说明：业务后端多Agent分析器与独立 AI 服务是两套实现，不要混为一个。

## 8. 本成员最可能被问的问题

1. 问：AnalysisTutorAgent 是否直接调用 OpenAI？答：业务后端的 AnalysisTutorAgent 不直接调用，它是规则/模板型；真实模型调用在 `ai-tutor-service` 的 LLMService 中。
2. 问：没有 Key 为什么还能返回？答：`effective_llm_mode` 会降级到 mock，保证演示和测试接口稳定。
3. 问：当前是否真的调用 OpenAI？答：当前 AI 服务健康检查显示 `llmMode=real`，说明服务配置了 Key 并进入真实模式；文档不展示 Key。
4. 问：五级提示怎么防止泄露答案？答：`response_parser.py` 会在 1-4 级强制隐藏完整代码，5 级才允许。
5. 问：shouldShowCode 由谁控制？答：业务后端和 AI 服务都会根据 hintLevel 控制，低等级为 False。
6. 问：提示词怎么区分任务类型？答：`PromptService` 根据 `task_type` 读取 `algorithm_prompt.txt`、`database_prompt.txt` 等，再拼接动作提示词。
7. 问：模型输出不是 JSON 怎么办？答：`parse_json_object` 会尝试提取 JSON，失败则使用 Mock fallback。
8. 问：ChatAgent 是否会直接给答案？答：低于 5 级时 `enforce_chat_safety` 会阻止完整代码。
9. 问：复盘依据是什么？答：题目、提交、测评结果、历史 AIRecord 和学生画像。
10. 问：这部分和成员二有什么关系？答：成员二负责发现代码错在哪里，成员一负责把错误转成教学式提示。

## 当前真实实现状态总览

- 业务后端：FastAPI + SQLModel，当前本地健康检查 8090 在线，数据库模式为 SQLite 演示库。
- 多Agent后端：真实返回 `agentTrace`，但 InteractionAgent、ControllerAgent、AnalysisTutorAgent 均为本地规则/模板逻辑。
- 成员一独立 AI 服务：`ai-tutor-service` 当前健康检查显示 `llmMode=real`，项目中已配置模型 Key（文档中已隐藏），会调用 OpenAI 兼容 `/chat/completions`；没有 Key 时按代码会降级到 Mock。
- 成员二测评服务：源码为 Spring Boot 4 + Gradle，支持 Java/Python/SQL 真执行；当前终端未配置 `JAVA_HOME`，本次自动测试未能启动，但项目中已有 2026-07-29 的 23 条接口验证证据。
- 成员五服务：当前 8094 运行的是 `app_dynamic.py`，会读取 `demo.db` 动态计算画像、推荐和教师分析；`app.py` 是更简单的 Mock 占位服务。
- 前端：React + Vite + Monaco Editor；当前 3000 未启动，源码显示运行/提交、AI助教、多Agent演示均走真实后端接口。
