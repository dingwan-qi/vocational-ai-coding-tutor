# 面向职业教育的编程智能评测与个性化AI助教系统

本项目面向职业教育中的编程教学场景，目标是把“代码评测、错误分析、分层提示、学习画像、个性化推荐和教师分析”串成一个可本地演示的教学闭环。学生提交代码后，系统先通过测评服务判断代码真实运行结果，再由 AI 助教结合题目、代码和评测结果给出解释与提示，最后沉淀提交记录、错题记录和学习画像。

## 核心流程

```text
学生请求
→ InteractionAgent 识别意图
→ ControllerAgent 制定执行计划
→ CodeEvaluationAgent 按需调用测评服务
→ RetrievalAgent 检索相关知识点
→ AnalysisTutorAgent 生成辅导结果
→ 前端展示评测结果、AI提示和 agentTrace
```

如果学生只是问知识点，ControllerAgent 会跳过 CodeEvaluationAgent，直接进入知识检索和分析辅导流程。

## 五名成员分工

| 成员 | 负责内容 | 当前代码位置 |
|---|---|---|
| 成员一（丁婉淇） | 项目统筹、个性化 AI 助教、错误分析、五级提示、AI问答、学习复盘 | `ai-tutor-service/`、`backend/app/routers/ai.py`、`backend/app/agents/analysis_agent.py` |
| 成员二 | 综合智能测评、代码评测Agent、Java/Python/SQL真实执行、多测试点、隐藏测试点、评分和错误识别 | `evaluation-service/`、`backend/app/agents/evaluation_agent.py` |
| 成员三 | 业务后端、数据库、认证、课程、任务、提交记录、服务联调、主控调度 | `backend/`、`database/`、`backend/app/agents/controller_agent.py` |
| 成员四 | 学生端与公共前端、在线编辑器、提交结果、AI助教页面、学习画像、错题本、资源中心、Agent轨迹展示 | `frontend/` |
| 成员五 | 知识点、题库、学习画像规则、个性化推荐、教师分析、成员五本地计算服务 | `docs/member5/`、`tools/mock-member5-service/app_dynamic.py`、`backend/app/agents/retrieval_agent.py` |

## Agent说明

| Agent | 类型 | 主要职责 | 调用的工具或服务 | 是否直接调用真实大模型 |
|---|---|---|---|---|
| InteractionAgent | 规则型 | 识别学生请求意图，如代码求助、知识提问、下一层提示 | 本地规则 | 否 |
| ControllerAgent | 调度型 | 根据意图生成执行计划，决定是否调用测评Agent | 本地规则 | 否 |
| CodeEvaluationAgent | 工具调用型 | 调用测评服务，汇总状态、得分、测试点和错误类型 | `evaluation-service` 的 `/api/evaluations` | 否 |
| RetrievalAgent | 本地检索型 | 根据题目、错误和问题检索相关知识点 | `backend/app/agents/knowledge_base.py` | 否 |
| AnalysisTutorAgent | 规则/模板型 | 根据评测结果和知识点生成后端链路中的辅导结果 | 本地模板逻辑 | 否 |
| ai-tutor-service | AI助教服务 | diagnose、hint、chat、review | OpenAI兼容接口；无Key时Mock降级 | real模式且配置Key时是 |

说明：项目不是“五个Agent全部调用大模型”。代码是否正确由测评服务和测试用例决定，大模型只负责解释、提示和复盘。

## 技术栈

| 模块 | 技术 |
|---|---|
| 前端 | React、TypeScript、Vite、Monaco Editor、Axios |
| 业务后端 | Python、FastAPI、SQLModel |
| AI助教服务 | Python、FastAPI、OpenAI兼容接口、Mock降级 |
| 测评服务 | Java 17、Spring Boot、Gradle、H2、真实子进程运行 |
| 数据与演示 | SQLite 本地演示数据库；可通过环境变量切换数据库配置 |
| 题库与画像 | JSON题库数据、规则计算、成员五本地服务 |

## 项目目录

```text
frontend/                 学生端前端页面
backend/                  业务后端、接口、多Agent编排
database/                 数据库连接和数据模型
ai-tutor-service/         独立AI助教服务
evaluation-service/       Java Spring Boot综合测评服务
tools/mock-member5-service/ 画像、推荐、教师分析本地服务
tools/mock-evaluation-service/ 备用Mock测评服务
docs/member5/             成员五知识点、题库、画像推荐规范
docs/integration/         最终整合与测试报告
scripts/start-final-demo.ps1 一键启动本地演示环境
```

## 环境要求

- Python 3.10+。
- Node.js 18+。
- Java 17。
- 前端使用 npm。
- Java测评服务优先使用项目自带 Gradle Wrapper，也可使用 `scripts/start-final-demo.ps1` 中配置的本地 Gradle/JDK。

## 环境变量

不要提交真实 `.env`。示例配置只写占位符：

```text
LLM_MODE=real
LLM_API_KEY=your_api_key
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-4o-mini

DB_TYPE=sqlite
SQLITE_PATH=./demo.db
DATABASE_URL=sqlite:///./demo.db
JWT_SECRET=replace_with_secure_secret

AI_SERVICE_URL=http://127.0.0.1:8011
EVALUATION_SERVICE_URL=http://127.0.0.1:8002
RECOMMENDATION_SERVICE_URL=http://127.0.0.1:8094
```

## 本地启动

推荐使用一键脚本：

```powershell
cd C:\Users\lnovo\Desktop\vocational-ai-coding-tutor
powershell -ExecutionPolicy Bypass -File .\scripts\start-final-demo.ps1 -Restart
```

该脚本会启动：

| 服务 | 地址 | 健康检查 |
|---|---|---|
| 前端 | `http://127.0.0.1:3000` | 打开首页 |
| 业务后端 | `http://127.0.0.1:8090` | `http://127.0.0.1:8090/api/health` |
| AI助教服务 | `http://127.0.0.1:8011` | `http://127.0.0.1:8011/health` |
| Java测评服务 | `http://127.0.0.1:8002` | `http://127.0.0.1:8002/api/evaluations/health` |
| 画像推荐服务 | `http://127.0.0.1:8094` | `http://127.0.0.1:8094/api/health` |

## 单独启动命令

业务后端：

```powershell
cd C:\Users\lnovo\Desktop\vocational-ai-coding-tutor
$env:PYTHONPATH="backend"
$env:DB_TYPE="sqlite"
$env:SQLITE_PATH="./demo.db"
$env:AI_SERVICE_URL="http://127.0.0.1:8011"
$env:EVALUATION_SERVICE_URL="http://127.0.0.1:8002"
$env:RECOMMENDATION_SERVICE_URL="http://127.0.0.1:8094"
python -m uvicorn app.main:app --host 127.0.0.1 --port 8090 --reload
```

AI助教服务：

```powershell
cd C:\Users\lnovo\Desktop\vocational-ai-coding-tutor\ai-tutor-service
python -m uvicorn app.main:app --host 127.0.0.1 --port 8011 --reload
```

Java测评服务：

```powershell
cd C:\Users\lnovo\Desktop\vocational-ai-coding-tutor\evaluation-service
.\gradlew.bat bootRun
```

成员五画像推荐服务：

```powershell
cd C:\Users\lnovo\Desktop\vocational-ai-coding-tutor\tools\mock-member5-service
python -m uvicorn app_dynamic:app --host 127.0.0.1 --port 8094 --reload
```

前端：

```powershell
cd C:\Users\lnovo\Desktop\vocational-ai-coding-tutor\frontend
$env:VITE_BACKEND_PROXY_TARGET="http://127.0.0.1:8090"
npm run dev -- --host 127.0.0.1 --port 3000
```

## 核心接口

| 接口 | 用途 |
|---|---|
| `POST /api/auth/register`、`POST /api/auth/login` | 用户注册和登录 |
| `GET /api/courses`、`POST /api/courses` | 课程查询和教师创建课程 |
| `GET /api/tasks`、`POST /api/tasks` | 任务查询和教师创建题目 |
| `POST /api/submissions` | 学生提交代码并触发测评 |
| `GET /api/submissions/{id}/evaluation` | 查看评测结果 |
| `GET /api/ai/diagnose/{submission_id}` | 获取AI诊断 |
| `POST /api/ai/chat` | AI问答 |
| `GET /api/ai/review/{submission_id}` | 学习复盘 |
| `POST /api/agents/process` | 多Agent统一处理入口 |
| `GET /api/agents/health` | 多Agent健康检查 |
| `POST /api/evaluations` | 综合测评服务入口 |
| `GET /api/evaluations/health` | 测评服务健康检查 |
| `GET /api/profiles/{student_id}` | 学习画像 |
| `GET /api/recommendations/{student_id}` | 个性化推荐 |
| `GET /api/resources` | 学习资源 |

## 演示流程

1. 打开前端首页，查看学习仪表盘。
2. 进入任务列表，选择“计算 1 到 n 的整数和”。
3. 在编辑器提交错误代码，例如 `range(1, n)`。
4. 查看提交详情，确认测评结果为输出不符合预期。
5. 进入 AI 助教，请求提示。
6. 继续请求下一层提示，观察 `hintLevel` 变化。
7. 修改为 `range(1, n + 1)` 后重新提交，确认全部通过。
8. 打开学习画像、错题本、资源中心和推荐。
9. 使用后端 docs 创建新题目，展示教师端题目管理能力。
10. 打开多Agent演示页，观察 `agentTrace`。

## 真实实现状态

| 功能 | 状态 | 实现方式 | 说明 |
|---|---|---|---|
| 学生端页面 | 已实现 | React页面 | 登录、首页、课程、任务、编辑器、提交详情、AI助教、画像、错题本、资源中心 |
| 代码评测 | 真实工具调用 | Java Spring Boot服务 | 支持 Java/Python/SQL，多测试点、隐藏测试点、超时和评分 |
| 多Agent链路 | 已实现 | 后端真实执行 | `agentTrace` 来自后端返回，不是前端写死 |
| AnalysisTutorAgent | 规则/模板实现 | 后端本地逻辑 | 后端链路不直接调用大模型 |
| ai-tutor-service | real/mock双模式 | OpenAI兼容接口 | 配置Key且 `LLM_MODE=real` 时调用真实模型，无Key时Mock降级 |
| RetrievalAgent | 本地检索 | 关键词和相似度规则 | 不是完整向量数据库RAG |
| 学习画像 | 已实现/规则计算 | 业务后端和成员五服务读取提交记录 | 当前本地演示使用 SQLite `demo.db` |
| 个性化推荐 | 规则实现 | 成员五服务 | 根据画像、薄弱知识点和 `priority` 推荐 |
| 教师分析 | 本地演示接口 | 成员五服务 | 可展示班级分析、错误统计和教学建议 |
| 教师端前端 | 部分实现 | 主要通过后端docs演示 | 当前没有完整独立教师管理前端页面 |

## 安全说明

- API Key 通过环境变量读取，不提交 `.env`。
- 测评服务设置超时、输出限制和临时目录。
- 隐藏测试点只展示是否通过，不展示输入输出详情。
- 当前 Java/Python 运行仍是本机子进程演示环境，不等同于生产级沙箱。
- 正式部署建议使用 Docker、gVisor 或独立虚拟机隔离不可信代码。

## 测试方式

业务后端：

```powershell
cd C:\Users\lnovo\Desktop\vocational-ai-coding-tutor
$env:PYTHONPATH="backend"
python -m pytest backend/tests
```

AI助教服务：

```powershell
cd C:\Users\lnovo\Desktop\vocational-ai-coding-tutor\ai-tutor-service
python -m pytest
```

Java测评服务：

```powershell
cd C:\Users\lnovo\Desktop\vocational-ai-coding-tutor\evaluation-service
.\gradlew.bat clean test
.\gradlew.bat clean build
```

前端：

```powershell
cd C:\Users\lnovo\Desktop\vocational-ai-coding-tutor\frontend
npm run build
```

## Git分支协作

最终整合分支：

```text
integration/final-team-project-20260729
```

已整合的远程成员分支包括：

```text
origin/develop
origin/feature/ai-tutor
origin/feature/evaluation-engine
origin/feature/backend-core
origin/feature/student-web
origin/feature/member5-formal-data-v1
origin/feature/member5-profile-recommendation-spec
```

`origin/feature/member5-knowledge-points` 为草稿知识点分支，其核心内容已被正式数据分支替代，因此没有整分支合并。

## 当前限制和后续计划

- 将本地知识检索升级为向量数据库 RAG。
- 将后端 AnalysisTutorAgent 进一步接入真实大模型推理。
- 完善独立教师端前端页面。
- 将测评执行升级为容器化沙箱。
- 完善生产数据库迁移、权限控制和部署脚本。
