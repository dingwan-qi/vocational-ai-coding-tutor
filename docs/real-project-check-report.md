# 真实项目检查报告

检查时间：2026-07-29 10:30-10:44

## 技术栈确认

- 学生端前端：React + Vite + TypeScript，端口3000，npm run build已通过。
- 业务后端：Python FastAPI，端口8090，本地演示数据库为SQLite demo.db。
- AI助教服务：Python FastAPI，端口8011，/health返回llmMode=real，说明本次环境已配置OpenAI API Key。
- 代码测评服务：Java Spring Boot + Gradle，端口8002，Gradle test通过。
- 成员五画像推荐服务：Python FastAPI本地服务，端口8094，连接demo.db。

## 真实运行结果

- 五个服务健康检查均返回200。
- Java测评服务实际执行Python错误代码返回WRONG_ANSWER、0分；正确代码返回ACCEPTED、100分。
- /api/agents/process 返回 InteractionAgent、ControllerAgent、CodeEvaluationAgent、RetrievalAgent、AnalysisTutorAgent 五段Trace。
- 学习画像在两次真实提交后显示提交次数2、通过率50%、1/2已通过。
- 隐藏测试点在学生结果页不展示输入、预期输出和实际输出。

## 功能边界

- 教师分析接口存在，但前端未发现正式教师端页面路由。
- CodeEvaluationAgent当前候选修复为内部规则生成，真实重新测评验证通过；未直接调用大模型生成候选修复。
- AI助教独立服务已配置OpenAI real模式；未配置Key时会降级mock。
