# 个性化练习推荐规则 v1.0

## 1. 文档目的

本文档定义成员五个性化练习推荐服务的输入数据、候选题筛选规则、优先级规则和输出结构。

推荐结果由成员五负责计算，业务后端负责统一保存和向前端提供查询接口。

## 2. 推荐流程

1. 业务后端读取学生最新能力画像；
2. 业务后端将能力画像、历史提交和可推荐题目传给成员五；
3. 成员五识别学生薄弱知识点；
4. 成员五筛选符合条件的候选题；
5. 成员五计算推荐优先级；
6. 成员五生成推荐原因；
7. 成员五返回推荐结果；
8. 业务后端统一保存；
9. 学生通过推荐接口查看结果。

## 3. 推荐服务输入

成员五推荐服务至少需要以下数据：

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| studentId | string | 是 | 学生编号 |
| overallLevel | string | 是 | 当前综合等级 |
| overallScore | integer | 是 | 当前综合得分 |
| knowledgeMastery | array | 是 | 知识点掌握情况 |
| abilityDimensions | object | 是 | 六项能力维度 |
| recentSubmissions | array | 否 | 最近提交记录 |
| recentErrorTypes | array | 否 | 最近错误类型 |
| completedTaskIds | array | 否 | 已经完成的题目编号 |
| recentRecommendedTaskIds | array | 否 | 最近已推荐的题目编号 |
| candidateTasks | array | 是 | 当前可推荐题目 |

## 4. 固定值

### 4.1 difficulty

- basic
- practice
- advanced

### 4.2 overallLevel

- beginner
- intermediate
- advanced

### 4.3 priority

priority使用整数。

- 1为最高优先级；
- 数字越大，优先级越低；
- 推荐结果按照priority升序排列。

## 5. 候选题基本条件

候选题必须同时满足：

1. enabled等于true；
2. 当前第一阶段只推荐phase1题目；
3. taskId不能为空；
4. title不能为空；
5. difficulty必须是固定值；
6. knowledgePoints不能为空；
7. 每个知识点必须同时包含ID和名称；
8. 题目至少命中一个学生已学习或薄弱知识点。

以下题目不进入正式推荐：

- enabled等于false的题目；
- phase2题目；
- 字段不完整的题目；
- 已经从题库删除的题目；
- 与学生当前学习范围完全无关的题目。

## 6. 薄弱知识点识别

根据masteryScore划分知识点状态：

| masteryScore | 状态 |
|---:|---|
| 0～39 | 严重薄弱 |
| 40～59 | 薄弱 |
| 60～79 | 需要巩固 |
| 80～100 | 已较好掌握 |

优先推荐严重薄弱和薄弱知识点对应的题目。

## 7. priority计算规则

### 7.1 priority等于1

满足下列任意条件：

- 知识点掌握度低于40；
- 同一possibleErrorType近期连续出现3次及以上；
- 同一知识点连续3次提交未通过；
- 学生在该知识点使用过hintLevel 4或5，仍未完成题目。

该级别表示需要立即补强。

### 7.2 priority等于2

满足下列任意条件：

- 知识点掌握度为40～59；
- 最近一次相关题目未通过；
- 同一知识点近期出现2次相同错误；
- 相关题目需要提交3次及以上才通过。

该级别表示优先巩固。

### 7.3 priority等于3

满足下列任意条件：

- 知识点掌握度为60～79；
- 基础题已经通过，但practice题完成不足；
- 需要通过相似题目巩固知识迁移能力。

该级别表示一般巩固。

### 7.4 priority等于4

满足以下情况：

- 知识点掌握度达到80及以上；
- 当前知识点已经基本掌握；
- 推荐更高难度或综合应用题。

该级别表示拓展训练。

### 7.5 priority等于5

适用于：

- 学生暂时没有明显薄弱知识点；
- 可用学习数据不足；
- 系统提供一般性练习；
- 作为兜底推荐。

## 8. 难度选择规则

### 8.1 beginner

推荐顺序：

1. basic；
2. practice；
3. 暂不主动推荐advanced。

### 8.2 intermediate

推荐顺序：

1. practice；
2. basic薄弱知识点复习；
3. advanced拓展。

### 8.3 advanced

推荐顺序：

1. advanced；
2. practice综合题；
3. 对严重薄弱知识点补充basic题。

## 9. 根据掌握度选择难度

| masteryScore | 推荐难度 |
|---:|---|
| 0～39 | basic |
| 40～59 | basic或practice |
| 60～79 | practice |
| 80～100 | practice或advanced |

当overallLevel和知识点掌握度冲突时，优先考虑知识点掌握度。

例如：

学生overallLevel为advanced，但SQL连接查询掌握度只有32，仍应优先推荐SQL的basic题。

## 10. 错误类型与题目匹配

推荐服务应优先选择relatedErrorTypes与学生近期错误匹配的题目。

示例：

| possibleErrorType | 推荐方向 |
|---|---|
| grammar_mistake | 基础语法题 |
| data_type_confuse | 类型转换和数据类型题 |
| loop_logic_error | 循环和边界控制题 |
| branch_logic_error | 条件判断题 |
| array_index_error | 数组、列表和索引题 |
| function_use_error | 函数定义和调用题 |
| algorithm_logic_wrong | 算法步骤和综合逻辑题 |
| sql_keyword_error | SQL基础查询题 |
| join_logic_mistake | SQL连接查询题 |
| group_agg_error | 分组和聚合题 |
| request_method_misuse | HTTP请求方法题 |
| param_handle_error | 请求参数处理题 |
| response_struct_error | 接口响应结构题 |
| unknown_knowledge_error | 根据低掌握度知识点推荐 |

## 11. 避免重复推荐

为避免学生反复看到同一道题，应采用以下规则：

1. 最近一次已经推荐的题目，下一次降低排序；
2. 最近连续推荐2次的题目，暂时不再推荐；
3. 已经满分通过的题目，原则上不再优先推荐；
4. 已通过题目只有在知识点仍然薄弱时，才可以作为复习题重新推荐；
5. 同一批推荐结果中不得出现重复taskId。

## 12. 已完成题目处理

### 已满分通过

- 默认降低推荐优先级；
- 可以推荐更高难度的同知识点题目。

### 低分通过

- 可以继续推荐同知识点的practice题；
- 不建议立即重复原题。

### 多次未通过

- 优先推荐更低难度的前置题；
- 推荐原因中说明需要补充基础知识。

## 13. 前置知识点处理

当目标知识点存在prerequisites时：

1. 检查学生是否掌握前置知识点；
2. 前置知识点掌握度低于60时，先推荐前置知识点题目；
3. 前置知识点达到60后，再推荐目标知识点；
4. 推荐原因中说明前置关系。

示例：

当前目标为INNER JOIN连接查询，但学生对SELECT和WHERE掌握度较低，应先推荐基础查询题。

## 14. 推荐数量

建议每次返回5道题。

候选题不足5道时，可以少于5道，但不得用重复题目凑数量。

建议组成：

- priority 1：最多2道；
- priority 2：最多2道；
- priority 3～5：最多1道；
- 同一知识点默认最多推荐2道。

## 15. 排序规则

推荐结果首先按照priority升序排列。

priority相同时，按照以下顺序排列：

1. masteryScore更低的知识点优先；
2. 相同错误出现次数更多的优先；
3. 最近未通过的题目优先；
4. 未被推荐过的题目优先；
5. difficulty更符合学生当前水平的优先；
6. taskId升序作为最终稳定排序。

## 16. 推荐原因生成

每条推荐必须包含reason。

推荐原因应说明：

- 对应的薄弱知识点；
- 当前掌握度情况；
- 最近可能出现的错误；
- 为什么推荐这道题。

正确示例：

该知识点掌握度为38，近期多次出现join_logic_mistake，建议优先完成连接查询基础练习。

不建议使用过于笼统的内容：

推荐你完成这道题。

## 17. 推荐输出字段

每条推荐至少包含：

| 字段 | 说明 |
|---|---|
| taskId | 题目编号 |
| title | 题目名称 |
| taskType | 题目类型 |
| language | 编程语言或技术类型 |
| difficulty | 题目难度 |
| priority | 推荐优先级 |
| knowledgePoints | 关联知识点ID和名称 |
| reason | 推荐原因 |

## 18. 输出示例

```json
{
  "taskId": "task_sql_005",
  "title": "查询学生选课成绩",
  "taskType": "database",
  "language": "sql",
  "difficulty": "practice",
  "priority": 1,
  "knowledgePoints": [
    {
      "knowledgePointId": "sql.join.inner",
      "knowledgePointName": "INNER JOIN连接查询"
    }
  ],
  "reason": "SQL连接查询掌握度较低，近期多次出现连接逻辑错误，建议优先练习。"
}
