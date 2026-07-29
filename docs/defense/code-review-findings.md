# 代码审核发现：答辩风险清单

## 阻塞运行

- 当前检查时 `http://127.0.0.1:8002/api/evaluations/health` 未连接成功，说明成员二 Java 测评服务当前未启动。
- 当前终端运行 `evaluation-service` 测试失败，原因是 `JAVA_HOME` 未设置且 PATH 中找不到 `java`。这属于运行环境问题，不是源码语法问题。
- 当前 `http://127.0.0.1:3000/` 未连接成功，说明前端当前未启动。

## 影响核心流程

- 如果 8002 未启动，提交代码会进入 `SYSTEM_ERROR` 或测评服务调用失败，AI提示也会缺少真实测评依据。
- 多Agent `session_store.py` 使用内存字典保存会话，服务重启后会话丢失，不是数据库持久化。

## 答辩容易被问住

- `backend/app/agents/analysis_agent.py` 是规则模板，不直接调用大模型；不能把它说成真实LLM Agent。
- `backend/app/agents/interaction_agent.py` 是关键词规则，不是模型意图识别。
- `backend/app/agents/knowledge_base.py` 是词频相似度检索，不是向量数据库RAG。
- `CodeEvaluationAgent` 候选修复是确定性规则生成，不是大模型生成。

## 接口不一致

- 成员二测评服务兼容 `sourceCode` 和 `code`，后端也做了兼容；答辩时要说明这是为了适配成员接口。
- `hintLevel` 和 `currentHintLevel` 在不同层含义不同：请求侧是当前/请求提示等级，返回侧是本次提示等级。

## Mock未标注

- `ai-tutor-service` 无Key时会走 `MockLLMService`，PPT和答辩必须标注为降级模式。
- `tools/mock-member5-service/app.py` 是静态Mock；当前运行的 `app_dynamic.py` 虽然读取SQLite，但仍是本地演示规则服务。
- `frontend/src/services/agents.ts` 中多Agent示例题和错误代码是预设演示数据。

## 安全风险

- `.env` 中存在模型 Key，文档和PPT不能展示完整内容。
- `backend/app/config.py` 默认 `SECRET_KEY` 是演示值，生产环境必须替换。
- `backend/app/main.py` CORS 允许所有来源，生产环境需要限制。
- 测评安全当前是轻量源码规则、超时和内存限制，不能替代 Docker/容器沙箱。

## 代码规范问题

- 部分文件中出现中文乱码痕迹，例如早期提示文本和部分错误消息，答辩演示前应优先检查页面显示。
- `backend/app/agents/base.py` fallback 文本存在编码损坏风险。
- AI历史记录里曾出现 `????`，虽然前端过滤了一部分，但应避免答辩时触发乱码路径。

## 文档问题

- PPT中不能把所有Agent都说成真实大模型Agent，应区分规则型、工具调用型、真实LLM型和本地检索型。
- 需要在演示前确认 3000、8090、8002、8011、8094 是否都启动。

## 当前最严重问题

最严重的是运行环境：8002 当前未启动且当前终端找不到 Java。如果正式演示要展示真实测评，必须先配置 Java/JAVA_HOME 或使用能启动 Java 的一键脚本环境。
