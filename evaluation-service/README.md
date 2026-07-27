# 成员2：综合智能测评模块

项目：职业院校编程课程智能助教与代码评测平台

## 功能

- Java 基础代码检查
- Python 基础代码检查
- SQL 关键字、连接和聚合检查
- HTML、CSS、JavaScript 基础检查
- 后端接口请求方式、状态码和参数检查
- 统一返回错误类型、错误信息和错误行号

## 运行环境

- JDK 17
- Spring Boot 4.1.0
- Gradle

## 启动

在 IntelliJ IDEA 中打开项目，运行：

`Member2CodeEvaluationApplication.java`

## 健康检查

浏览器访问：

`http://localhost:8002/api/evaluations/health`

## 测评接口

`POST http://localhost:8002/api/evaluations`

示例请求：

```json
{
  "language": "java",
  "code": "for(int i=0;i<=arr.length;i++){System.out.println(arr[i]);}"
}
```

示例返回：

```json
{
  "success": false,
  "status": "FAILED",
  "errorType": "array_index_error",
  "message": "循环条件可能导致数组下标越界，数组最后一个下标应为 length - 1",
  "line": 1
}
```
