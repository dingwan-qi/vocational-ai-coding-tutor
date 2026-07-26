# 成员五接口 Mock 数据

## 1. 文件用途

本目录提供成员五相关接口的模拟响应数据，供前端页面开发、业务后端联调和接口结构评审使用。

这些文件只用于开发和测试，不代表数据已经写入正式数据库。

## 2. 文件列表

### profile_response.json

对应学生能力画像查询接口：

GET /api/profiles/{studentId}

主要返回：

- 学生编号
- 综合能力等级
- 综合得分
- 知识点掌握情况
- 六项能力维度
- 提交和提示使用统计

overallLevel 固定值：

- beginner
- intermediate
- advanced

### recommendation_response.json

对应个性化推荐查询接口：

GET /api/recommendations/{studentId}

主要返回：

- 推荐题目
- 题目类型
- 编程语言
- 难度
- 推荐优先级
- 关联知识点
- 推荐原因

priority 使用整数：

- 1为最高优先级
- 数字越大，优先级越低
- 返回列表应按照priority升序排列

difficulty 固定值：

- basic
- practice
- advanced

### teacher_analysis_response.json

对应教师分析接口：

GET /api/teacher/analysis

查询参数：

- classId：必填
- courseId：选填
- startTime：选填
- endTime：选填

主要返回：

- 班级学生人数
- 活跃学生人数
- 任务完成率
- 平均成绩
- 平均提交次数
- AI提示使用次数
- 学生等级分布
- 常见错误类型
- 薄弱知识点
- 各级提示使用次数

## 3. 统一响应结构

所有接口统一使用：

```json
{
  "code": 200,
  "message": "success",
  "data": {},
  "timestamp": "2026-07-26T23:50:00"
}
{
  "knowledgePointId": "sql.join.inner",
  "knowledgePointName": "INNER JOIN连接查询"
}
