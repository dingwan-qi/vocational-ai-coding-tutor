# 项目代码关系图

## 1. 项目总目录关系

```mermaid
flowchart TD
  R["vocational-ai-coding-tutor"]
  R --> F["frontend React学生端"]
  R --> B["backend FastAPI业务后端"]
  R --> D["database SQLModel模型"]
  R --> A["ai-tutor-service AI助教服务"]
  R --> E["evaluation-service Spring Boot测评服务"]
  R --> M5["tools/mock-member5-service 画像推荐服务"]
  R --> Docs["docs 答辩文档和证据"]
  R --> Scripts["scripts 本地启动脚本"]
```

## 2. 五个成员模块关系

```mermaid
flowchart LR
  M4["成员四：前端与交互"] --> M3["成员三：业务后端与主控"]
  M3 --> M2["成员二：代码测评"]
  M3 --> M1["成员一：AI助教"]
  M3 --> M5["成员五：检索画像推荐"]
  M5 --> M1
  M2 --> M1
```

## 3. 五Agent调用关系

```mermaid
flowchart TD
  U["学生请求"] --> IA["InteractionAgent 规则识别"]
  IA --> CA["ControllerAgent 生成计划"]
  CA -->|代码调试/提示| EA["CodeEvaluationAgent 工具调用"]
  CA -->|知识提问| RA["RetrievalAgent 本地检索"]
  EA --> RA
  RA --> AA["AnalysisTutorAgent 规则辅导"]
  AA --> Resp["agentTrace + finalResponse"]
```

## 4. 前端到后端调用关系

```mermaid
flowchart TD
  Editor["Editor页面"] -->|POST /api/submissions| Backend["FastAPI业务后端"]
  Result["SubmissionResult页面"] -->|GET evaluation/diagnose| Backend
  AIPage["AIAssistant页面"] -->|POST /api/ai/chat| Backend
  AgentDemo["AgentDemo页面"] -->|POST /api/agents/process| Backend
  Profile["Profile页面"] -->|GET /api/profiles/:id| Backend
```

## 5. 后端到评测服务

```mermaid
flowchart LR
  Backend["SubmissionService / CodeEvaluationAgent"] --> Client["ServiceClient.call_evaluation"]
  Client -->|POST http://localhost:8002/api/evaluations| Eval["Spring Boot EvaluationController"]
  Eval --> Router["EvaluationService"]
  Router --> Java["JavaEvaluator"]
  Router --> Python["PythonEvaluator"]
  Router --> SQL["SqlEvaluator"]
  Java --> Proc["ProcessRunner"]
  Python --> Proc
  SQL --> H2["H2内存数据库"]
```

## 6. 后端到AI助教服务

```mermaid
flowchart LR
  Backend["SubmissionService / ai.py"] --> AIClient["ServiceClient或httpx"]
  AIClient --> AITutor["ai-tutor-service"]
  AITutor --> LLM["LLMService"]
  LLM -->|real且有Key| OpenAI["OpenAI兼容API"]
  LLM -.->|无Key或mock| Mock["MockLLMService"]
  LLM --> Parser["response_parser安全校验"]
```

## 7. 检索和推荐调用关系

```mermaid
flowchart TD
  RA["RetrievalAgent"] --> KB["knowledge_base.py KNOWLEDGE_ITEMS"]
  RA -.->|需要画像/推荐| M5["成员五服务 8094"]
  M5 --> DB["demo.db"]
  ProfileAPI["/api/profiles/:id"] --> DB
  ProfileAPI --> M5
  RecAPI["/api/recommendations/:id"] --> M5
```

## 8. 数据库存储关系

```mermaid
erDiagram
  USERS ||--o{ ENROLLMENTS : enrolls
  COURSES ||--o{ TASKS : contains
  TASKS ||--o{ TEST_CASES : has
  TASKS ||--o{ LEARNING_TASKS : published_as
  USERS ||--o{ SUBMISSIONS : submits
  LEARNING_TASKS ||--o{ SUBMISSIONS : receives
  SUBMISSIONS ||--|| EVALUATION_RESULTS : has
  SUBMISSIONS ||--o{ AI_RECORDS : has
  USERS ||--o{ HINT_USAGE_LOGS : uses
  USERS ||--|| ABILITY_PROFILES : owns
  USERS ||--o{ RECOMMENDATIONS : receives
```

## 未完全接通或需要标注

```mermaid
flowchart LR
  RetrievalAgent -.->|"不是向量数据库RAG"| VectorDB["向量库 规划"]
  SessionStore -.->|"内存保存，非持久化"| PersistentSession["数据库会话 规划"]
  SourceGuard -.->|"轻量规则，不是Docker沙箱"| Sandbox["生产沙箱 待完善"]
```
