# 项目运行演示视频录制操作流程

## 一、录制前准备

- 关闭微信、QQ、浏览器通知、系统弹窗。
- 关闭无关浏览器标签，只保留前端、后端 docs、AI health、成员五 health。
- 不打开 `.env`、数据库连接配置、JWT配置文件。
- 浏览器缩放建议 90% 或 100%，保证 `agentTrace` 和提示内容能看清。
- 分辨率建议 1920×1080，30 FPS，横屏录制。
- 麦克风开启，系统声音可关闭。
- 鼠标指针显示，移动要慢。
- 提前登录前端账号；如果登录过期，先重新登录。
- 准备好知识点提问 JSON，录制时直接复制。
- 准备好错误代码和正确代码，但正式主流程建议使用 AgentDemo 内置案例，减少手敲失误。

## 二、服务启动顺序

推荐直接使用最终演示脚本。

```powershell
cd C:\Users\lnovo\Desktop\vocational-ai-coding-tutor
powershell -ExecutionPolicy Bypass -File .\scripts\start-final-demo.ps1 -Restart
```

这个脚本会按顺序启动：

1. AI助教服务：`http://127.0.0.1:8011`
2. Java测评服务：`http://127.0.0.1:8002`
3. 成员五画像推荐服务：`http://127.0.0.1:8094`
4. 业务后端：`http://127.0.0.1:8090`
5. 前端：`http://127.0.0.1:3000`

### AI助教服务

单独启动命令：

```powershell
cd C:\Users\lnovo\Desktop\vocational-ai-coding-tutor\ai-tutor-service
python -m uvicorn app.main:app --host 127.0.0.1 --port 8011 --reload
```

健康检查：`http://127.0.0.1:8011/health`。
正常标志：返回 `service=ai-tutor-service`、`status=UP`、`llmMode=real` 或 `mock`。
失败处理：如果提示端口占用，先访问 health；如果能访问，说明已有服务在运行，不要重复启动。

### Java测评服务

推荐由 `start-final-demo.ps1` 启动，因为脚本会配置项目自带 JDK 和 Gradle。

健康检查：`http://127.0.0.1:8002/api/evaluations/health`。
正常标志：返回 `member2-code-evaluation` 和 `status=UP`。
失败处理：如果日志提示 8002 已占用，先打开健康检查；如果健康检查正常，可以继续录制。

### 成员五服务

单独启动命令：

```powershell
cd C:\Users\lnovo\Desktop\vocational-ai-coding-tutor\tools\mock-member5-service
python -m uvicorn app_dynamic:app --host 127.0.0.1 --port 8094 --reload
```

健康检查：`http://127.0.0.1:8094/api/health`。
正常标志：返回 `member5-profile-recommendation-service`、`mock=false`、`database=...demo.db`。

### 业务后端

单独启动命令：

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

健康检查：`http://127.0.0.1:8090/api/health`。
文档地址：`http://127.0.0.1:8090/docs`。

### 前端

单独启动命令：

```powershell
cd C:\Users\lnovo\Desktop\vocational-ai-coding-tutor\frontend
$env:VITE_BACKEND_PROXY_TARGET="http://127.0.0.1:8090"
npm run dev -- --host 127.0.0.1 --port 3000
```

访问地址：`http://127.0.0.1:3000`。
失败处理：如果打不开，确认前端窗口没有报错，确认 3000 没被其他服务占用。

## 三、正式录制步骤

### 第1步：打开首页

操作内容：打开 `http://127.0.0.1:3000/#/`。
预计用时：30秒。
讲稿：使用【0:00—0:30】项目开场。
可能问题：未登录。
备用操作：先登录，再回到首页或任务列表。

### 第2步：打开多Agent演示页

操作内容：点击“多Agent演示”，或打开 `/#/agents`。
预计用时：40秒。
讲稿：使用【0:30—1:10】。
可能问题：页面加载慢。
备用操作：提前打开该页面，录制时直接切换。

### 第3步：运行错误案例

操作内容：选择提示等级 1，点击“运行示例”。
预计用时：70秒。
讲稿：使用【1:10—2:20】。
可能问题：结果等待超过3秒。
备用操作：念过渡句：“后台正在调用评测服务执行代码，并记录各Agent状态。”

### 第4步：展示评测结果和agentTrace

操作内容：展示识别意图、测评状态、Agent执行轨迹、共享状态。
预计用时：70秒。
讲稿：使用【2:20—3:30】。
可能问题：字段太多。
备用操作：只讲 `agentName`、`action`、`status`、`durationMs`。

### 第5步：展示第二级提示

操作内容：切换提示等级 2，再点击“运行示例”。
预计用时：50秒。
讲稿：使用【3:30—4:20】。
可能问题：页面滚动位置不对。
备用操作：滚到“分析与辅导Agent输出”区域。

### 第6步：展示动态路由

操作内容：打开 `http://127.0.0.1:8090/docs`，执行 `/api/agents/process` 知识点提问 JSON。
预计用时：60秒。
讲稿：使用【4:20—5:20】。
可能问题：Swagger JSON粘贴错误。
备用操作：提前把 JSON 放到剪贴板；如果失败，直接展示已成功运行过的接口返回页面，不伪造截图。

### 第7步：展示AI服务模式

操作内容：打开 `http://127.0.0.1:8011/health`。
预计用时：45秒。
讲稿：使用【5:20—6:05】。
可能问题：显示 mock。
备用操作：如实说“本次为Mock降级模式，项目保留真实模型接口”。

### 第8步：展示画像推荐

操作内容：打开 `/#/profile`；如果前端未登录或加载慢，打开 `http://127.0.0.1:8094/api/health` 和推荐接口。
预计用时：45秒。
讲稿：使用【6:05—6:50】。
可能问题：画像数据不明显。
备用操作：只展示健康接口和说明它读取 `demo.db`。

### 第9步：总结

操作内容：回到多Agent演示页或首页。
预计用时：40秒。
讲稿：使用【6:50—7:30】。
