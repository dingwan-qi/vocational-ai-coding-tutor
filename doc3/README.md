# 系统业务后端与数据库模块

## 模块职责

本模块是整个编程智能评测与个性化AI助教系统的后端模块，负责：

1. **用户认证** — 学生/教师注册、登录、JWT身份认证与权限管理
2. **业务数据管理** — 课程、知识点、题目、学习任务的CRUD
3. **核心流程串联** — 接收学生提交 → 调用测评模块(成员二) → 调用AI助教(成员一) → 代理推荐模块(成员五)
4. **数据持久化** — 保存所有业务数据、提交记录、测评结果、AI对话记录

## 技术栈

| 层面 | 技术 |
|------|------|
| 框架 | FastAPI 0.115 |
| ORM | SQLModel (SQLAlchemy + Pydantic) |
| 数据库 | MySQL 8.0 |
| 认证 | JWT (python-jose + passlib/bcrypt) |
| HTTP客户端 | httpx (AsyncClient) |
| 迁移工具 | Alembic |

## 目录结构

```
项目根目录/
├── backend/                     # 系统业务后端（FastAPI应用）
│   ├── app/
│   │   ├── main.py              # FastAPI入口，路由注册
│   │   ├── config.py            # 配置（数据库、JWT、外部服务地址）
│   │   ├── schemas/             # Pydantic请求/响应Schema
│   │   │   ├── common.py        # 统一返回格式、枚举常量
│   │   │   ├── submission.py    # 提交相关Schema
│   │   │   ├── evaluation.py    # 测评调用Schema
│   │   │   └── ai.py            # AI调用Schema
│   │   ├── routers/             # API路由
│   │   │   ├── auth.py          # /api/auth/* (注册、登录)
│   │   │   ├── courses.py       # /api/courses/* (课程、选课管理)
│   │   │   ├── knowledge_points.py # /api/knowledge-points/*
│   │   │   ├── tasks.py         # /api/tasks/* (题目、学习任务管理)
│   │   │   ├── submissions.py   # /api/submissions/* (核心提交流程)
│   │   │   └── profiles.py      # /api/profiles/*, /api/recommendations/*
│   │   ├── services/            # 业务逻辑层
│   │   │   ├── auth_service.py  # JWT认证、密码哈希
│   │   │   ├── submission_service.py # 核心流程编排：提交→测评→AI
│   │   │   └── client_service.py # HTTP客户端，调用成员一/二/五
│   │   └── middleware/
│   │       └── auth_middleware.py  # JWT认证中间件
│   ├── requirements.txt
│   ├── README.md
│   └── INTEGRATION_NOTES.md     # 各成员对接注意事项
│
├── database/                    # 数据库模块（独立）
│   ├── connection.py            # 数据库引擎、Session管理、建表
│   └── models/                  # SQLModel数据模型（12张表）
│       ├── user.py              # 用户表
│       ├── course.py            # 课程 + 选课表
│       ├── knowledge_point.py   # 知识点表
│       ├── task.py              # 题目 + 测试用例 + 学习任务表
│       ├── submission.py        # 提交记录表
│       ├── evaluation.py        # 测评结果表
│       ├── ai_record.py         # AI诊断/提示记录表
│       └── ability.py           # 能力画像 + 推荐 + 提示使用记录表
```

## 数据库表设计

共12张核心表：

| 表名 | 说明 | 关键字段 |
|------|------|---------|
| `users` | 用户（学生/教师） | username, role, hashedPassword |
| `courses` | 课程 | courseName, teacherId |
| `enrollments` | 选课关系 | courseId, studentId |
| `knowledge_points` | 知识点 | knowledgePointId(如common.problem.understanding), domain, learningStage |
| `tasks` | 题目 | title, taskType, language, difficulty, knowledgePoints |
| `test_cases` | 测试用例 | taskId, input, expectedOutput, isHidden, score |
| `learning_tasks` | 教师发布的学习任务 | taskId, courseId, startTime, endTime, maxAttempts |
| `submissions` | 学生提交记录 | submissionId(业务ID), studentId, taskType, sourceCode, status |
| `evaluation_results` | 测评结果(成员二返回) | submissionId, evaluationStatus, score, testCaseResults |
| `ai_records` | AI诊断/提示/复盘(成员一返回) | submissionId, recordType, diagnosis, hint, hintLevel |
| `ability_profiles` | 能力画像(成员五返回) | studentId, overallLevel, overallScore, knowledgeMastery |
| `recommendations` | 推荐结果(成员五返回) | studentId, taskId, reason, priority |
| `hint_usage_logs` | 提示使用统计 | studentId, submissionId, hintLevel, hintType |

## 完整API接口清单

### 认证接口

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| POST | `/api/auth/register` | 学生/教师注册 | 否 |
| POST | `/api/auth/login` | 登录获取JWT | 否 |
| GET | `/api/auth/me` | 获取当前用户信息 | 是 |

### 课程接口

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| GET | `/api/courses` | 课程列表(分页/筛选) | 否 |
| POST | `/api/courses` | 教师创建课程 | 教师 |
| GET | `/api/courses/{id}` | 课程详情 | 否 |
| POST | `/api/courses/{id}/students` | 学生加入课程 | 是 |
| GET | `/api/courses/{id}/students` | 课程学生列表 | 是 |

### 知识点接口

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| GET | `/api/knowledge-points` | 知识点列表(分页/按domain筛选) | 否 |
| GET | `/api/knowledge-points/domains` | 知识点领域统计 | 否 |

### 题目与学习任务接口

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| GET | `/api/tasks` | 题目列表(分页/多条件筛选) | 否 |
| POST | `/api/tasks` | 教师创建题目(含测试用例) | 教师 |
| GET | `/api/tasks/{id}` | 题目详情(含测试用例) | 否 |
| GET | `/api/tasks/{id}/learning-tasks` | 题目下的学习任务 | 否 |
| POST | `/api/tasks/{id}/learning-tasks` | 教师创建学习任务 | 教师 |

### 提交与测评接口

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| POST | `/api/submissions` | 提交代码(触发完整流程) | 是 |
| GET | `/api/submissions/{submissionId}` | 提交详情(含测评+AI记录) | 是 |
| GET | `/api/submissions/{submissionId}/ai-records` | AI记录列表 | 是 |
| POST | `/api/submissions/{submissionId}/hint` | 请求下一级AI提示(1~5级) | 是 |
| POST | `/api/submissions/{submissionId}/chat` | 学生追问AI | 是 |
| POST | `/api/submissions/{submissionId}/review` | 请求AI学习复盘 | 是 |

### 画像与推荐接口

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| GET | `/api/profiles/{studentId}` | 学生能力画像 | 是(本人) |
| GET | `/api/recommendations/{studentId}` | 个性化推荐 | 是(本人) |

## 核心业务流程

```
Student submits code
       │
       ▼
  POST /api/submissions
       │
       ├─ 1. 生成 submissionId，保存提交记录(status=RUNNING)
       ├─ 2. 获取任务测试用例
       │
       ▼
  调用成员二 POST /api/evaluations (HTTP)
       │
       ├─ 发送: submissionId, taskType, language, sourceCode, testCases
       ├─ 接收: evaluationStatus, score, testCaseResults, errorMessage...
       │
       ▼
  保存 EvaluationResult，更新 submission.status/score
       │
       ├─ (submitType=run: 到此结束，返回结果)
       │
       ▼ (submitType=submit 时继续)
  调用成员一 POST /api/ai/diagnose (HTTP)
       │
       ├─ 发送: studentId, task, submission, evaluationResult, studentProfile, context
       ├─ 接收: diagnosis, hint, hintLevel, knowledgePoints, question...
       │
       ▼
  保存 AIRecord (recordType=diagnose)
       │
       ▼
  返回完整结果: submission + evaluationResult + aiDiagnosis
       │
       ▼ (后续)
  学生可继续请求:
    ├─ POST /api/submissions/{id}/hint   → 成员一 /api/ai/hint   → 更高层级提示(1~5级)
    ├─ POST /api/submissions/{id}/chat   → 成员一 /api/ai/chat   → 学生追问
    └─ POST /api/submissions/{id}/review → 成员一 /api/ai/review → 学习复盘
```

## 与各成员对接说明

### 与成员一（AI助教模块）对接

本模块**调用**成员一提供的接口：

| 调用方向 | 本模块 → 成员一 |
|---------|----------------|
| 接口1 | `POST {AI_SERVICE_URL}/api/ai/diagnose` — 错误诊断 |
| 接口2 | `POST {AI_SERVICE_URL}/api/ai/hint` — 分层提示(1~5级) |
| 接口3 | `POST {AI_SERVICE_URL}/api/ai/chat` — 学生追问 |
| 接口4 | `POST {AI_SERVICE_URL}/api/ai/review` — 学习复盘 |

请求/响应格式见 `app/schemas/ai.py`。所有AI请求统一嵌套结构包含 `context` 字段，
与成员一 README 的接口定义完全对齐。

### 与成员二（综合测评模块）对接

本模块**调用**成员二提供的接口：

| 调用方向 | 本模块 → 成员二 |
|---------|----------------|
| 接口 | `POST {EVALUATION_SERVICE_URL}/api/evaluations` |
| 接口 | `GET {EVALUATION_SERVICE_URL}/api/evaluations/{id}` |

请求/响应格式见 `app/schemas/evaluation.py`。

测评结果数据结构完全符合统一接口规范：
- 通用字段：submissionId, evaluationStatus, score, passedCount, totalCount, testCaseResults...
- SQL扩展：expectedColumns, actualColumns, expectedRowCount, actualRowCount
- 前端扩展：checks[]
- 后端扩展：apiResults[]

### 与成员五（推荐模块）对接

本模块**代理**成员五的接口：

| 调用方向 | 本模块 → 成员五 |
|---------|----------------|
| 接口1 | `GET {RECOMMENDATION_SERVICE_URL}/api/profiles/{studentId}` |
| 接口2 | `GET {RECOMMENDATION_SERVICE_URL}/api/recommendations/{studentId}` |

### 与成员四（学生端前端）对接

成员四**调用**本模块的所有接口。前端不直接访问测评服务或AI服务，所有数据由本后端统一转发。

## 快速启动

### 1. 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
# 数据库配置
export DB_HOST=localhost
export DB_PORT=3306
export DB_USER=root
export DB_PASSWORD=your-local-db-password
export DB_NAME=code_eval_platform

# JWT密钥（生产环境必须修改）
export SECRET_KEY=your-secure-random-key-here

# 外部服务地址（成员一:8001, 成员二:8002, 成员五:8003）
export AI_SERVICE_URL=http://localhost:8001
export EVALUATION_SERVICE_URL=http://localhost:8002
export RECOMMENDATION_SERVICE_URL=http://localhost:8003
```

### 3. 创建数据库

```sql
CREATE DATABASE IF NOT EXISTS code_eval_platform
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;
```

### 4. 启动服务

```bash
# 开发模式（带热重载）
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# 生产模式
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### 5. 访问API文档

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
