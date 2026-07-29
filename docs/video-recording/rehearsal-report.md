# 最终运行彩排报告

彩排时间：2026-07-29。
彩排方式：实际启动并访问服务健康接口，真实调用测评接口和 `/api/agents/process`，再按页面流程估算录制时间。

## 1. 实际总时长

推荐正式录制时长：约 7分30秒。
允许范围：7分至8分。

## 2. 每个环节耗时

| 环节 | 预计耗时 | 彩排结果 |
|---|---:|---|
| 项目介绍 | 30秒 | 可控 |
| 多Agent架构 | 40秒 | 可控 |
| 运行错误案例 | 70秒 | 接口约数秒返回 |
| 展示AgentTrace | 70秒 | 内容较多，需要只讲重点 |
| 分层提示 | 50秒 | 可控 |
| 动态路由 | 60秒 | Swagger操作需提前复制JSON |
| AI模式 | 45秒 | health接口稳定 |
| 画像推荐 | 45秒 | 建议简短展示 |
| 总结 | 40秒 | 可控 |

## 3. 页面加载时间

- 前端 `3000`：已验证可打开。
- 后端 `8090`：健康检查正常。
- 测评 `8002`：健康检查正常。
- AI `8011`：健康检查正常，当前 `llmMode=real`。
- 成员五 `8094`：健康检查正常，读取 `demo.db`。

## 4. 接口验证结果

真实测评接口验证：

- 第一版错误代码：`COMPILE_ERROR`，0分，0/6。
- 第二版代码：`RUNTIME_ERROR`，0分，0/6。
- 最终正确代码：`ACCEPTED`，100分，6/6。

多Agent接口验证：

- 错误代码一级提示：trace 包含 `InteractionAgent`、`ControllerAgent`、`CodeEvaluationAgent`、`RetrievalAgent`、`AnalysisTutorAgent`。
- 错误代码二级提示：`hintLevel=2`，`shouldShowCode=false`。
- 知识点提问：`agentPlan=[RetrievalAgent, AnalysisTutorAgent]`，跳过 `CodeEvaluationAgent`。

## 5. 演讲稿是否同步

基本同步。需要注意：

- 展示 trace 时不要逐字段读。
- Swagger 动态路由 JSON 要提前复制。
- AI health 只展示 `llmMode`，不要打开配置文件。

## 6. 哪些句子太长

“不同Agent实现方式不一样”这一段容易说长，正式录制时控制在20秒内。

## 7. 哪些操作容易失误

- Swagger JSON 粘贴格式错误。
- 多Agent页面没有滚到结果区。
- 误打开 `.env` 或终端显示 Key。
- 8002 已占用时重复启动第二个测评服务。

## 8. 哪些画面需要放大

- AgentTrace 区域。
- `agentPlan` 返回字段。
- `llmMode=real` 字段。
- 测评状态和分数。

## 9. 最终推荐的视频时长

建议正式视频控制在 7分20秒至7分50秒。超过8分钟时，删除画像推荐部分。
