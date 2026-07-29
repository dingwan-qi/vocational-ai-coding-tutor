# 多测试点配置说明

## 推荐数量

- Java / Python：每题建议 6～8 个测试点。
- SQL：每题建议 3～5 套独立数据集。
- 公开测试点建议 1～2 个，其余设为隐藏测试点。

测评器不会固定限制为两个测试点，会执行请求中传入的全部 `testCases`。SQL 也可以使用别名 `sqlTestCases`。

## Java / Python 测试点字段

```json
{
  "name": "最小边界",
  "input": "1\n",
  "expectedOutput": "1",
  "score": 15,
  "isHidden": true
}
```

- `name`：测试点名称，可省略。
- `input`：标准输入。
- `expectedOutput`：预期输出。
- `score`：测试点分值。全部分值最终会归一化为 100 分。
- `isHidden` / `hidden`：隐藏测试点。隐藏后接口不会返回输入、预期输出、实际输出和错误详情。

## SQL 多数据集字段

```json
{
  "name": "无人满足",
  "sqlSetup": "CREATE TABLE ...; INSERT INTO ...;",
  "expectedOutput": "",
  "score": 20,
  "isHidden": true,
  "ignoreRowOrder": false
}
```

每个 SQL 测试点都会：

1. 创建一套全新的 H2 内存数据库；
2. 执行该测试点自己的 `sqlSetup`；
3. 执行学生提交的 SQL；
4. 比较结果；
5. 销毁数据库并继续下一个测试点。

`ignoreRowOrder=true` 时，结果行顺序不同也可以通过，重复行仍会保留并参与比较。

## 可直接测试的示例

- `examples/java-six-test-points.json`
- `examples/python-six-test-points.json`
- `examples/sql-five-datasets.json`
