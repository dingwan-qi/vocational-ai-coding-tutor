# PPT内容来源表

| 页码 | 页面标题 | 对应成员 | 对应代码目录/接口 | 对应截图 | 是否使用Mock | 内容依据 |
|---|---|---|---|---|---|---|
| 1 | 封面和新分工 | 全组 | 项目目录与附件要求 | - | 无 | 已实现/真实分工 |
| 2 | 项目背景 | 全组 | docs/evidence截图 | 05-submission-result-real.png | 无 | 真实结果页 |
| 3 | 项目目标 | 全组 | ai-tutor-service /health | 12-ai-docs-real.png | 无Key时mock，本次real | OpenAI real模式 |
| 4 | 真实完成情况 | 全组 | 端口健康检查 | - | 成员五本地演示服务 | 真实接口200 |
| 5-6 | 多Agent架构 | 成员三 | backend/app/agents | 08-agent-demo-after-real.png | 否 | /api/agents/process |
| 8-10 | 分析与辅导Agent | 成员一 | backend/app/agents/analysis_agent.py; ai-tutor-service | 06,12,15 | AI无Key时mock，本次real | llmMode=real |
| 11-13 | 代码评测Agent | 成员二 | backend/app/agents/evaluation_agent.py; evaluation-service | 05,13,16,19 | 否 | 真实测评服务 |
| 14-16 | 主控后端与数据库 | 成员三 | backend/app/agents; database; docs | 08,11,14,17 | SQLite本地演示 | FastAPI 8090 |
| 17-19 | 学生端前端 | 成员四 | frontend/src/pages | 02,03,04,05,06,08 | 否 | React/Vite真实页面 |
| 20-22 | RAG与推荐 | 成员五 | tools/mock-member5-service/app_dynamic.py | 09,10,14,18 | 本地演示服务 | 画像随提交变化 |
| 23 | 演示闭环和总结 | 全组 | 真实截图和接口响应 | 08,09 | 否 | 完整流程 |
