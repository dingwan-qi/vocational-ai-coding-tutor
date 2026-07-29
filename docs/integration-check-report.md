# 本地集成检查报告

检查日期：2026-07-27  
本地仓库：`C:\Users\lnovo\.codex\.chatgpt-projects\g-p-6a63325d121881919956b6a2116d9a20\vocational-ai-coding-tutor`  
本地集成分支：`integration/video-demo`  
远程仓库：`https://github.com/dingwan-qi/vocational-ai-coding-tutor.git`

## 1. 远程分支列表

- `origin/main`：`ce5f79a`，初始提交
- `origin/develop`：`46bb654`，已合并成员一 AI 助教
- `origin/feature/ai-tutor`：`644aa1a`，成员一 AI 助教模块
- `origin/feature/backend-core`：`33c9642`，业务后端与数据库
- `origin/feature/evaluation-engine`：`e30c890`，成员二综合测评模块
- `origin/feature/student-web`：`845dad2`，学生端前端
- `origin/feature/member5-knowledge-points`：`2d5106b`，成员五知识点草稿
- `origin/feature/member5-formal-data-v1`：`f384448`，成员五正式知识点和题库数据
- `origin/feature/member5-profile-recommendation-spec`：`867fccf`，成员五画像、推荐、教师分析规格和Mock数据

## 2. 分支与模块情况

### 成员一：AI 助教

- 分支：`origin/feature/ai-tutor`
- 目录：`ai-tutor-service/`
- 状态：已合并到 `develop`
- 内容：FastAPI AI 助教服务，包含诊断、提示、追问、复盘接口，支持 Mock/真实模型模式。
- 测试：`pytest` 通过，`19 passed`

### 成员二：综合测评

- 分支：`origin/feature/evaluation-engine`
- 目录：`evaluation-service/`
- 状态：未合并到 `develop`，已整合到本地分支
- 内容：Spring Boot/Gradle 测评服务，包含 Python、Java、SQL、前端、后端接口等基础 evaluator。
- 问题：本机没有 Java/JAVA_HOME，`.\gradlew.bat test` 无法执行。
- 接口问题：原端口为 `8080`，与业务后端冲突；已在本地集成分支改为 `8002`。
- 字段问题：原错误类型为小写分类；已在本地演示适配为统一 `possibleErrorType` 风格枚举。

### 成员三：业务后端与数据库

- 分支：`origin/feature/backend-core`
- 目录：`backend/`、`database/`、`doc3/`
- 状态：未合并到 `develop`，已整合到本地分支
- 内容：FastAPI + SQLModel 后端，包含认证、课程、题目、提交、知识点、画像代理等接口。
- 已修复：默认数据库从硬编码 MySQL 改为 SQLite 演示模式，可通过 `DB_TYPE=mysql` 切回 MySQL。
- 已修复：注册密码哈希从 `passlib[bcrypt]` 改为 PBKDF2，避免 bcrypt 5 兼容问题。
- 验证：`/api/health`、注册、登录通过。

### 成员四：学生端前端

- 分支：`origin/feature/student-web`
- 目录：`frontend/`
- 状态：未合并到 `develop`，已整合到本地分支
- 内容：Vite + React 学生端，包含登录、注册、课程、题目、编辑器、提交结果、AI 助教、个人画像等页面。
- 已修复：Vite alias 从 `/src` 改为项目内绝对路径，并将配置改为 `vite.config.mjs`。
- 已修复：`HintLevel` 从 4 级补齐为 5 级。
- 测试：`npm.cmd run build` 通过。

### 成员五：画像、推荐、教师分析、知识点与题库

- 分支：
  - `origin/feature/member5-knowledge-points`
  - `origin/feature/member5-formal-data-v1`
  - `origin/feature/member5-profile-recommendation-spec`
- 目录：`docs/member5/`
- 状态：未合并到 `develop`，已整合到本地分支
- 内容：知识点草稿、正式知识点/题库 JSON、画像计算和推荐规则文档、教师分析接口文档、Mock 响应数据。
- 结论：成员五当前提交主要是字段/知识点/规则文档和 Mock 数据，不等于推荐服务、教师端页面已经完成。
- 演示处理：新增 `tools/mock-member5-service/`，仅用于本地录制演示。

## 3. 严重程度分类问题

### 阻塞运行

- 评测模块需要 Java；当前本机 `java` 和 `JAVA_HOME` 缺失，不能运行 `gradlew test`。
- 后端原默认 MySQL 配置会阻塞本地演示；已改为 SQLite 演示默认。
- 后端原 bcrypt 依赖与当前环境不兼容，注册失败；已改为 PBKDF2。

### 影响主要功能

- 成员五没有可运行服务，只有文档和 Mock 数据；已补演示用 Mock 服务。
- 业务后端调用成员二时预期统一测评结构，但成员二返回 `success/status/errorType/message`；已在后端客户端增加适配。

### 影响接口联调

- 成员二端口原为 `8080`，和业务后端冲突；已改为 `8002`。
- 字段标准不一致：
  - 后端原难度 `easy/medium/hard`，已改为 `basic/practice/advanced`。
  - 前端原提示等级 1-4，已改为 1-5。
  - AI 助教原 `knowledgePoints` 在部分返回中仍为字符串数组，成员五标准为对象数组；当前主要通过后端/前端适配和报告标注处理。

### 只影响展示

- 前端 Vite 在 Codex 沙箱权限下会因 esbuild 访问上级目录失败；正常本机权限下 `npm.cmd run build` 和一键启动检查通过。

### 文档问题

- `evaluation-service/README.md` 原端口说明为 `8080`，已改为 `8002`。
- 新增录制说明和本报告，明确 Mock 范围。

## 4. 已修复的问题

- 新增根 `.gitignore`，排除 `.env`、缓存、虚拟环境、node_modules、dist、logs、demo.db 等。
- 整合成员三、四、五和成员二真实提交目录到 `integration/video-demo`。
- 清理后端分支带入的 `__pycache__` 和 `.pyc`。
- 后端默认 SQLite 演示模式。
- 后端健康检查改为统一 `code/message/data/timestamp`。
- 后端密码哈希改为 PBKDF2。
- 后端兼容成员二旧测评返回结构。
- 前端提示等级补齐为 1-5。
- Vite 配置改为 `vite.config.mjs`，alias 指向项目内绝对路径。
- 评测服务端口改为 `8002`。
- 新增 `tools/mock-evaluation-service/`。
- 新增 `tools/mock-member5-service/`。
- 新增 `scripts/start-demo.ps1`、`scripts/check-demo.ps1`、`scripts/stop-demo.ps1`。
- 新增 `docs/demo-data/sum-1-to-n-demo.json`。

## 5. 测试与验证结果

- AI 服务：`pytest`，结果 `19 passed`
- 前端：`npm.cmd install` 成功；`npm.cmd run build` 成功
- 后端：Python 导入和语法检查通过；服务启动后 `/api/health` 返回 200
- 后端认证：注册和登录接口返回 200
- 评测服务：`.\gradlew.bat test` 未执行成功，原因是本机缺少 Java/JAVA_HOME
- Mock 测评：`GET /api/evaluations/health` 返回 200；错误代码测评返回 `WRONG_ANSWER`
- Mock 成员五：`GET /api/health` 返回 200
- 一键检查：`scripts/check-demo.ps1` 全部 200

## 6. Mock 使用范围

- `tools/mock-evaluation-service/`：仅用于 Java 缺失或正式测评服务未启动时的视频演示。
- `tools/mock-member5-service/`：仅用于成员五暂无可运行服务时的视频演示。
- AI 助教服务默认由启动脚本设置 `LLM_MODE=mock`，避免录制时依赖真实 API Key。

必须在演示中说明：

```text
当前录制使用Mock测评结果，仅用于演示AI助教与前端、后端之间的数据流程。
```

## 7. 是否适合录制视频

适合录制“本地集成演示版”，范围建议为：

1. 启动所有服务。
2. 展示前端学生端页面。
3. 展示 Mock 测评服务返回错误结果。
4. 展示 AI 助教一级/二级提示。
5. 修改 `range(1, n)` 为 `range(1, n + 1)`。
6. 展示 Mock 测评通过结果。
7. 展示 AI 学习复盘。

不建议在答辩中声称：

- 已完成真实代码沙箱测评。
- 已完成完整推荐系统。
- 已完成教师端正式页面。
- 已完成生产级数据库和权限系统。
- 成员五服务已经正式实现。

## 8. 尚未修复或需要组员确认

- 评测模块需要安装 Java 17 后再运行 `gradlew test`。
- 成员二最终 `possibleErrorType` 标准需要继续确认。
- 成员五当前为文档和 Mock 数据，正式计算服务尚未提交。
- 前后端完整业务流依赖后端种子数据，当前录制建议使用演示数据和 Mock 服务。
- AI 助教与全组知识点对象格式仍建议后续统一为 `{ knowledgePointId, knowledgePointName }`。
