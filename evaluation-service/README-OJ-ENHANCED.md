# 综合智能测评模块（修复版）

服务端口：`8002`

## 本次修复

- Java 使用真实 `javac` 编译和 JVM 子进程运行，逐个比较测试用例输出。
- Python 使用真实语法检查和独立子进程运行。
- Java/Python 即使前面的测试用例失败，也会继续执行剩余测试用例。
- 支持测试用例 `score` 权重；没有填写时自动平均分配，总分固定为 100。
- 支持 `isHidden` / `hidden` 字段；隐藏测试点只返回状态和得分，不泄露输入、预期输出、实际输出或错误详情。
- SQL 支持最多 50 套独立数据集循环测评，建议每题配置 3～5 套；每个测试点都会创建全新的 H2 内存数据库并真实执行。
- 统一返回 `{code,message,data,timestamp}`。
- 请求兼容旧字段：`sourceCode`、`timeLimit`、`memoryLimit`。
- 结果 `data` 同时输出新旧字段，例如 `passedTestCases` 与 `passedCount`。
- 清理学生进程继承的敏感环境变量，超时时终止子进程树。
- Java/Python 增加文件、网络、进程和动态执行等危险操作的轻量拦截。
- Linux/macOS 下 Python 通过 `resource` 尝试施加内存与 CPU 硬限制；Windows 下仍以超时和源代码防护为主。

## 重新启动

必须先停止旧的 `8002` 服务，随后使用清理启动脚本，避免继续加载压缩包中的旧 `.class`：

Windows：

```powershell
cd evaluation-service
.\start-clean.bat
```

或手动执行：

```powershell
.\gradlew.bat clean bootRun
```

健康检查：

```text
GET http://localhost:8002/api/evaluations/health
```

返回示例：

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "service": "member2-code-evaluation",
    "status": "UP",
    "port": 8002,
    "message": "综合智能测评模块运行正常"
  },
  "timestamp": "2026-07-28T00:00:00Z"
}
```

## Java / Python 多测试点

Java 和 Python 建议每题配置 6～8 个测试点：2 个公开测试点加 4～6 个隐藏测试点。服务会执行请求中的全部 `testCases`，不会固定限制为两个。

完整请求示例：

```text
examples/java-six-test-points.json
examples/python-six-test-points.json
```

单个测试点格式：

```json
{
  "name": "最小边界",
  "input": "1\n",
  "expectedOutput": "1",
  "score": 15,
  "isHidden": true
}
```

隐藏测试点返回示例：

```json
{
  "index": 3,
  "name": "最小边界",
  "status": "WRONG_ANSWER",
  "input": null,
  "expectedOutput": null,
  "actualOutput": null,
  "stderr": null,
  "score": 15,
  "earnedScore": 0,
  "hidden": true
}
```

## SQL 多数据集请求

SQL 可以使用 `testCases` 或别名 `sqlTestCases`。每个测试点都有自己的 `sqlSetup` 和 `expectedOutput`，不同数据集彼此隔离。建议每题配置 3～5 套数据。

```json
{
  "language": "sql",
  "code": "SELECT name FROM student WHERE score >= 80 ORDER BY id",
  "sqlTestCases": [
    {
      "name": "普通数据",
      "sqlSetup": "CREATE TABLE student(id INT, name VARCHAR(20), score INT); INSERT INTO student VALUES(1,'A',90),(2,'B',80),(3,'C',70);",
      "expectedOutput": "A\nB",
      "score": 40,
      "isHidden": false
    },
    {
      "name": "无人满足",
      "sqlSetup": "CREATE TABLE student(id INT, name VARCHAR(20), score INT); INSERT INTO student VALUES(1,'D',60),(2,'E',70);",
      "expectedOutput": "",
      "score": 30,
      "isHidden": true
    },
    {
      "name": "刚好等于边界",
      "sqlSetup": "CREATE TABLE student(id INT, name VARCHAR(20), score INT); INSERT INTO student VALUES(1,'F',79),(2,'G',80);",
      "expectedOutput": "G",
      "score": 30,
      "isHidden": true
    }
  ]
}
```

兼容旧版单数据集请求：顶层 `sqlSetup` 和 `expectedOutput` 仍可继续使用。完整五数据集示例位于：

```text
examples/sql-five-datasets.json
```

更详细的配置说明见 `TEST-POINTS.md`。

## 安全边界

该版本适合课程答辩、可信局域网和本机演示。它已经增加超时、Java 堆限制、Linux/macOS Python 资源限制、危险 API 拦截、临时目录和环境变量清理，但这些措施仍不等同于 Docker、gVisor 或独立虚拟机。不要直接部署到公网执行完全不可信代码。

如需允许文件类题目，可设置：

```text
EVALUATION_SOURCE_GUARD_ENABLED=false
```

关闭轻量源代码拦截，但此时必须改用容器沙箱。
