# 录制故障备用方案

## 前端打不开

检查：

- 访问 `http://127.0.0.1:3000`。
- 查看前端启动窗口是否报错。
- 确认 `frontend/package.json` 中启动命令是 `npm run dev`。

备用：

```powershell
cd C:\Users\lnovo\Desktop\vocational-ai-coding-tutor\frontend
$env:VITE_BACKEND_PROXY_TARGET="http://127.0.0.1:8090"
npm run dev -- --host 127.0.0.1 --port 3000
```

如果前端仍然打不开，可以暂时用后端 Swagger 展示 `/api/agents/process`，但不要用伪造截图。

## 后端接口失败

检查：

- 打开 `http://127.0.0.1:8090/api/health`。
- 查看业务后端窗口是否显示数据库初始化成功。

备用启动：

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

## 评测服务失败

检查：

- 打开 `http://127.0.0.1:8002/api/evaluations/health`。
- 如果启动日志提示 8002 已占用，但健康检查能访问，就继续录制。

备用：

```powershell
cd C:\Users\lnovo\Desktop\vocational-ai-coding-tutor
powershell -ExecutionPolicy Bypass -File .\scripts\start-final-demo.ps1 -Restart
```

说明：
正式视频里如果评测服务失败，不要继续演示“真实评测”，先停录修复。

## AI大模型请求失败

检查：

- 打开 `http://127.0.0.1:8011/health`。
- 看 `llmMode` 是 real 还是 mock。

如果变成 mock，演讲中改成：

```text
本次演示使用Mock降级模式，项目同时保留真实模型接口。
```

不要把 Mock 输出说成真实 OpenAI 生成。

## AgentTrace没有显示

检查：

- 打开 `http://127.0.0.1:8090/docs`。
- 手动执行 `/api/agents/process`。
- 查看返回里是否有 `agentTrace`。

如果接口有 trace、前端没显示，就是前端展示问题；如果接口也没有 trace，检查后端多Agent服务。

## 页面加载太慢

处理：

- 录制前提前打开首页、多Agent页、后端 docs、AI health、画像页。
- 等待过程超过3秒时讲过渡句。
- 剪辑时可以剪掉长时间等待，但不要剪掉关键结果。

## 演示中代码结果与预期不一致

使用 `demo-materials.md` 中的最终正确代码。
已经验证的结果：

- 第一版错误代码：`COMPILE_ERROR`。
- 第二版代码：`RUNTIME_ERROR`。
- 最终正确代码：`ACCEPTED`，100分，6/6。
