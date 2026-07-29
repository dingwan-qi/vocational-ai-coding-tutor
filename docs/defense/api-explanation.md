# 接口讲解文档

## 业务后端 FastAPI

| 方法 | 路径 | 成员 | 用途 | 请求参数 | 响应参数 | 调用方 | 被调用服务 | 实现状态 | 演示方式 | 常见错误 |
|---|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/health` | 成员三 | 后端健康检查 | 无 | status、service、database | 浏览器/脚本 | 数据库配置 | 真实 | 打开 8090 docs 或直接访问 | 后端未启动 |
| POST | `/api/auth/register` | 成员三/四 | 用户注册 | username、email、password、role | token、user | 注册页 | 数据库 | 真实 | 前端注册页 | 用户名重复 |
| POST | `/api/auth/login` | 成员三/四 | 登录 | username、password | token、user | 登录页 | 数据库 | 真实 | 前端登录页 | 密码错误 |
| GET | `/api/auth/me` | 成员三/四 | 当前用户 | JWT | user | 前端AuthGuard | 数据库 | 真实 | 登录后刷新 | token过期 |
| GET | `/api/courses` | 成员三/四 | 课程列表 | page、pageSize等 | items、total | 课程中心 | 数据库 | 真实 | 前端课程中心 | 未登录 |
| POST | `/api/courses` | 成员三/五 | 创建课程 | courseName等 | id、courseName | 教师/Swagger | 数据库 | 真实 | docs执行 | 权限不足 |
| GET | `/api/tasks` | 成员三/四/五 | 题目列表 | page、courseId、language等 | items、total | 任务列表 | 数据库 | 真实 | 前端任务列表 | 无题目 |
| GET | `/api/tasks/{task_id}` | 成员三/四/五 | 题目详情 | task_id | 题目、公开测试点 | 编辑器/详情页 | 数据库 | 真实 | 打开题目 | 隐藏点不显示 |
| POST | `/api/tasks` | 成员五/三 | 创建题目 | 题目、测试点 | id、title | 教师/Swagger | 数据库 | 真实 | docs执行 | 需要教师权限 |
| POST | `/api/submissions` | 成员三/二/一/四 | 提交代码并测评 | taskId、language、sourceCode、submitType | submission | 编辑器 | 8002、8011、数据库 | 真实 | 点击运行/提交 | 8002未启动 |
| GET | `/api/submissions` | 成员三/四 | 提交列表 | studentId、taskId等 | items、total | 错题本/历史 | 数据库 | 真实 | 前端历史 | 无记录 |
| GET | `/api/submissions/{id}` | 成员三/四 | 提交详情 | submission_id | submission | 提交结果页 | 数据库 | 真实 | 前端结果页 | id错误 |
| GET | `/api/submissions/{id}/evaluation` | 成员三/二/四 | 测评详情 | submission_id | evaluationResult | 提交结果页 | 数据库 | 真实 | 结果页测试点 | 测评未完成 |
| POST | `/api/submissions/{id}/hint` | 成员一/三 | 请求下一层提示 | hintLevel | AI提示 | AI助教 | 8011 | 真实/降级 | Swagger | AI服务未启动 |
| POST | `/api/submissions/{id}/chat` | 成员一/三 | 针对提交追问 | query/message | AI回复 | AI助教 | 8011 | 真实/降级 | AI聊天页 | 无提交记录 |
| POST | `/api/submissions/{id}/review` | 成员一/三 | 学习复盘 | 无/上下文 | review | AI助教 | 8011 | 真实/降级 | Swagger | AI服务异常 |
| GET | `/api/ai/diagnose/{submission_id}` | 成员一/三/四 | 读取已保存诊断 | submission_id | diagnosis、hint | 提交结果页 | 数据库 | 真实，未找到时保守兜底 | 结果页 | 没有AIRecord |
| POST | `/api/ai/chat` | 成员一/三/四 | 通用或针对提交聊天 | message、submissionId、currentHintLevel | ChatMessage | AI助教页 | 8011、数据库 | 真实/降级 | AI助教页 | AI服务不可用 |
| GET | `/api/ai/chat/history/{student_id}` | 成员一/三/四 | 聊天历史 | student_id、submissionId | messages | AI助教页 | 数据库 | 真实 | 切换页面后返回 | 权限不符 |
| GET | `/api/profiles/{student_id}` | 成员五/三/四 | 学习画像 | student_id | 画像数据 | 学习画像页 | SQLite、8094 | 真实计算+兜底 | 前端画像页 | 无提交记录 |
| GET | `/api/recommendations/{student_id}` | 成员五/三/四 | 推荐题目 | student_id | recommendations | 推荐/画像 | 8094 | 规则推荐 | 前端画像页 | 推荐为空 |
| GET | `/api/knowledge-points` | 成员五/三 | 知识点列表 | domain等 | items | 知识点页面/接口 | 数据库 | 真实 | docs | 数据未导入 |
| GET | `/api/resources` | 成员四/三 | 学习资源 | keyword、type等 | items | 资源中心 | 本地数据 | 演示实现 | 资源中心 | 筛选无结果 |
| GET | `/api/agents/health` | 成员三 | 多Agent健康 | 无 | agents、stateGraph | AgentDemo | 本地Agent | 真实 | `/agents`页 | 后端未启动 |
| POST | `/api/agents/process` | 成员三/全部 | 执行多Agent流程 | message、task、submission、hintLevel | agentTrace、evaluation、hint | AgentDemo | 8002/8094/本地Agent | 真实流程，部分Agent规则 | 点击运行示例 | 8002未启动 |
| POST | `/api/agents/sessions` | 成员三 | 创建Agent会话 | studentId、task、submission | AgentState | 调试/演示 | 内存存储 | 真实但非持久化 | Swagger | 重启丢失 |
| GET | `/api/agents/sessions/{id}/trace` | 成员三 | 查看Agent轨迹 | session_id | agentTrace | 演示/调试 | 内存存储 | 真实但非持久化 | Swagger | 会话不存在 |

## 成员二测评服务

| 方法 | 路径 | 成员 | 用途 | 请求参数 | 响应参数 | 实现状态 | 常见错误 |
|---|---|---|---|---|---|---|---|
| GET | `/api/evaluations/health` | 成员二 | 8002健康检查 | 无 | service、status、port | 真实；当前本次检查未启动 | 未启动/无Java环境 |
| POST | `/api/evaluations` | 成员二 | 代码测评 | language、sourceCode/code、testCases、timeLimit、memoryLimit | evaluationStatus、score、testCaseResults | Java/Python/SQL真实执行 | 代码为空、超时、编译失败 |

## 成员一 AI 助教服务

| 方法 | 路径 | 成员 | 用途 | 请求参数 | 响应参数 | 实现状态 |
|---|---|---|---|---|---|---|
| GET | `/health` | 成员一 | AI服务健康 | 无 | llmMode | 当前显示 real |
| POST | `/api/ai/diagnose` | 成员一 | 错误诊断 | TutorRequest | DiagnosisData | real或mock |
| POST | `/api/ai/hint` | 成员一 | 分层提示 | TutorRequest | HintData | real或mock，带安全校验 |
| POST | `/api/ai/chat` | 成员一 | 继续追问 | TutorRequest | ChatData | real或mock |
| POST | `/api/ai/review` | 成员一 | 学习复盘 | TutorRequest | ReviewData | real或mock |

## 成员五服务

| 方法 | 路径 | 成员 | 用途 | 实现状态 |
|---|---|---|---|---|
| GET | `/api/health` | 成员五 | 服务健康 | 当前 8094 为 app_dynamic，读取 SQLite |
| GET | `/api/profiles/{student_id}` | 成员五 | 动态画像 | 规则计算 |
| GET | `/api/recommendations/{student_id}` | 成员五 | 推荐题目 | 规则推荐 |
| GET | `/api/teacher/analysis` | 成员五 | 教师分析 | SQLite统计 |
