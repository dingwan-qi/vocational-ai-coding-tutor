# 视频录制说明

本说明用于录制本地集成演示版。当前版本包含真实 AI 助教服务、业务后端、学生端前端，以及演示用 Mock 测评服务和 Mock 成员五服务。

## 1. 录制前需要安装的软件

- Python 3.11+
- Node.js 和 npm
- 可选：Java 17。如果没有 Java，脚本会自动使用 Mock 测评服务。

## 2. 首次安装依赖

在仓库根目录执行：

```powershell
cd C:\Users\lnovo\.codex\.chatgpt-projects\g-p-6a63325d121881919956b6a2116d9a20\vocational-ai-coding-tutor
```

AI 助教依赖：

```powershell
cd ai-tutor-service
python -m pip install -r requirements.txt
cd ..
```

业务后端依赖：

```powershell
cd backend
python -m pip install -r requirements.txt
cd ..
```

前端依赖：

```powershell
cd frontend
npm.cmd install
cd ..
```

## 3. 一键启动

在仓库根目录执行：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\start-demo.ps1
```

启动后等待 5 到 10 秒，再执行：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\check-demo.ps1
```

全部为 `200` 后开始录制。

## 4. 服务地址

- 学生端前端：`http://127.0.0.1:3000`
- 业务后端健康检查：`http://127.0.0.1:8080/api/health`
- AI 助教 Swagger：`http://127.0.0.1:8001/docs`
- Mock 测评健康检查：`http://127.0.0.1:8002/api/evaluations/health`
- Mock 成员五健康检查：`http://127.0.0.1:8003/api/health`

## 5. 演示账号

当前没有固定种子账号。录制时可在前端注册一个学生账号，也可用后端接口注册：

```json
{
  "username": "demo_student",
  "email": "demo_student@example.com",
  "password": "Demo123456",
  "role": "student",
  "realName": "演示学生"
}
```

后端注册接口：

```text
POST http://127.0.0.1:8080/api/auth/register
```

登录接口：

```text
POST http://127.0.0.1:8080/api/auth/login
```

## 6. 演示数据

演示数据文件：

```text
docs/demo-data/sum-1-to-n-demo.json
```

题目：

```text
计算1到n的整数和
```

错误代码：

```python
n = int(input())
total = 0
for i in range(1, n):
    total += i
print(total)
```

修正代码：

```python
n = int(input())
total = 0
for i in range(1, n + 1):
    total += i
print(total)
```

错误结果：

```text
输入：10
预期输出：55
实际输出：45
possibleErrorType：LOOP_BOUNDARY_ERROR
```

## 7. 建议录制顺序

1. 打开终端，执行 `scripts/start-demo.ps1`。
2. 执行 `scripts/check-demo.ps1`，展示全部服务 200。
3. 打开 `http://127.0.0.1:3000`，展示学生端。
4. 注册或登录演示学生账号。
5. 展示“计算1到n的整数和”的错误代码。
6. 说明当前测评使用 Mock 测评服务，仅用于演示数据流程。
7. 展示 Mock 测评结果：`WRONG_ANSWER`、实际输出 `45`、预期输出 `55`。
8. 打开 AI 助教提示，展示一级提示。
9. 请求二级提示，展示知识点解释和引导问题。
10. 修改代码为 `range(1, n + 1)`。
11. 再次测评，展示 `ACCEPTED`。
12. 展示学习复盘。
13. 如展示推荐或教师分析，说明当前为成员五 Mock 服务，不是正式推荐系统。

## 8. 每一步建议讲什么

- 启动阶段：说明系统由前端、业务后端、AI 助教、测评服务和画像推荐服务组成。
- 测评阶段：说明正式测评模块需要 Java 环境，本地录制使用 Mock 测评结果。
- AI 提示阶段：强调 AI 不直接给完整答案，而是按 1 到 5 级逐步提示。
- 修正阶段：说明错误来自 Python `range` 右边界不包含结束值。
- 复盘阶段：说明复盘结果可用于后续能力画像和个性化推荐。

## 9. 哪些地方使用 Mock

- AI 助教：启动脚本默认 `LLM_MODE=mock`，避免录制依赖真实 API Key。
- 测评服务：本机无 Java 时使用 `tools/mock-evaluation-service/`。
- 成员五：当前无正式服务代码，使用 `tools/mock-member5-service/`。

## 10. 出错时快速恢复

停止服务：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\stop-demo.ps1
```

重新启动：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\start-demo.ps1
```

如果端口被占用，先执行停止脚本，再重启。日志位于：

```text
logs/
```

## 11. 录制结束后停止服务

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\stop-demo.ps1
```

不要把 `logs/`、`demo.db`、`.env`、`node_modules/`、`dist/` 提交到远程仓库。
