# 能力画像计算规则 v1.0

## 1. 文档目的

本文档定义成员五能力画像计算服务的输入字段、计算流程、评分规则和输出结构。

能力画像由成员五负责计算，最终结果由业务后端统一保存。

## 2. 更新流程

1. 学生提交代码；
2. 业务后端保存提交记录；
3. 业务后端调用测评模块；
4. 业务后端保存测评结果；
5. 业务后端主动调用成员五计算服务；
6. 成员五计算知识点掌握度、能力维度和综合等级；
7. 成员五返回计算结果；
8. 业务后端统一保存能力画像。

## 3. 计算服务输入

成员五计算服务至少需要接收以下字段：

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| studentId | string | 是 | 学生编号 |
| submissionId | string | 是 | 提交记录编号 |
| taskId | string | 是 | 题目编号 |
| taskType | string | 是 | 题目类型 |
| language | string | 是 | 编程语言或技术类型 |
| difficulty | string | 是 | 题目难度 |
| score | integer | 是 | 本次测评得分，0～100 |
| evaluationStatus | string | 是 | 测评状态 |
| knowledgePoints | array | 是 | 题目关联知识点 |
| possibleErrorType | string | 否 | 可能错误类型 |
| submissionCount | integer | 是 | 当前题目的提交次数 |
| completionTime | integer | 否 | 完成耗时，单位为秒 |
| hintCount | integer | 是 | 本次使用提示次数 |
| highestHintLevel | integer | 否 | 本次使用的最高提示等级 |

## 4. 固定值

### 4.1 difficulty

- basic
- practice
- advanced

### 4.2 overallLevel

- beginner
- intermediate
- advanced

### 4.3 hintLevel

- 1：思考方向
- 2：知识点讲解和引导问题
- 3：指出可能出错位置
- 4：局部修改建议或少量代码片段
- 5：完整思路或参考代码

### 4.4 possibleErrorType

通用编程：

- grammar_mistake
- data_type_confuse
- loop_logic_error
- branch_logic_error
- array_index_error
- function_use_error
- algorithm_logic_wrong

SQL：

- sql_keyword_error
- join_logic_mistake
- group_agg_error

前端：

- html_tag_spec_error
- css_style_rule_error
- js_logic_mistake

后端接口：

- request_method_misuse
- param_handle_error
- response_struct_error

兜底：

- unknown_knowledge_error

## 5. 本次有效得分

本次有效得分用于更新知识点掌握度。

计算公式：

有效得分 = 原始得分 × 难度系数 × 提交次数系数 × 提示使用系数

最终结果限制在0～100之间，并四舍五入为整数。

### 5.1 难度系数

| difficulty | 系数 |
|---|---:|
| basic | 1.00 |
| practice | 1.05 |
| advanced | 1.10 |

难题得分可以得到少量加权，但最终得分不得超过100。

### 5.2 提交次数系数

| submissionCount | 系数 |
|---:|---:|
| 1 | 1.00 |
| 2 | 0.95 |
| 3 | 0.90 |
| 4次及以上 | 0.85 |

提交次数只用于反映独立完成程度，不应造成过度扣分。

### 5.3 提示使用系数

| 最高提示等级 | 系数 |
|---:|---:|
| 未使用提示 | 1.00 |
| 1 | 0.98 |
| 2 | 0.95 |
| 3 | 0.90 |
| 4 | 0.82 |
| 5 | 0.70 |

使用高级提示后仍可获得学习成绩，但独立解决能力得分应适当降低。

## 6. 知识点掌握度

每道题可以关联一个或多个知识点。

本次题目的有效得分应同时作用于该题关联的所有知识点。

### 6.1 首次记录

学生第一次完成某个知识点相关题目时：

knowledgeMasteryScore = 本次有效得分

### 6.2 后续更新

已有历史掌握度时，采用加权更新：

新掌握度 = 历史掌握度 × 0.7 + 本次有效得分 × 0.3

结果四舍五入为整数，并限制在0～100之间。

这种计算方式能够避免一次偶然高分或低分造成画像大幅波动。

## 7. 知识点统计字段

每个知识点建议返回：

| 字段 | 说明 |
|---|---|
| knowledgePointId | 知识点编号 |
| knowledgePointName | 知识点名称 |
| masteryScore | 当前掌握度 |
| accuracy | 该知识点相关测试用例正确率 |
| submissionCount | 相关提交总次数 |
| passedCount | 通过次数 |
| errorCount | 错误次数 |
| hintCount | 提示使用总次数 |
| highestHintLevel | 历史最高提示等级 |
| mainErrorType | 出现次数最多的错误类型 |

## 8. 六项能力维度

能力画像统一包含以下六项：

- programming
- database
- frontend
- backend
- debugging
- independentProblemSolving

### 8.1 programming

根据Python、Java和通用编程知识点掌握度计算。

### 8.2 database

根据SQL和数据库相关知识点掌握度计算。

### 8.3 frontend

根据HTML、CSS和JavaScript知识点掌握度计算。

### 8.4 backend

根据后端接口和FastAPI相关知识点掌握度计算。

### 8.5 debugging

根据以下信息综合计算：

- 测评错误数量
- possibleErrorType
- 修改后是否通过
- 相同错误是否重复出现

### 8.6 independentProblemSolving

根据以下信息综合计算：

- 提交次数
- 提示使用次数
- 最高提示等级
- 是否在低等级提示下完成
- 是否依赖完整参考代码

## 9. 能力维度计算规则

某一能力维度有相关知识点数据时：

能力维度得分 = 该维度所有已学习知识点掌握度的平均值

暂时没有相关学习数据时：

- 返回0；
- 同时由前端标记为“暂无足够数据”；
- 不应将0直接解释为学生能力很差。

## 10. 综合得分

overallScore采用已有学习数据的能力维度加权平均。

建议权重：

| 能力维度 | 权重 |
|---|---:|
| programming | 25% |
| database | 15% |
| frontend | 15% |
| backend | 15% |
| debugging | 15% |
| independentProblemSolving | 15% |

没有学习数据的维度不参与本次平均，剩余维度权重按比例重新计算。

overallScore最终为0～100整数。

## 11. 综合等级

建议使用以下区间：

| overallScore | overallLevel |
|---:|---|
| 0～59 | beginner |
| 60～79 | intermediate |
| 80～100 | advanced |

该区间为成员五当前计算规则，后续可根据实际教学数据进行调整，但overallLevel固定值保持不变。

## 12. 重复计算处理

submissionId必须具有唯一性。

业务后端重复调用同一个submissionId时：

- 不得重复累计提交次数；
- 不得重复累计提示次数；
- 不得重复更新知识点掌握度；
- 应直接返回已经计算过的结果，或执行幂等更新。

## 13. 异常处理

出现以下情况时应拒绝计算：

- studentId为空；
- submissionId为空；
- taskId为空；
- score不在0～100范围；
- difficulty不是固定值；
- hintLevel不在1～5范围；
- knowledgePoints为空；
- knowledgePointId为空。

possibleErrorType不在固定值中时，可转换为：

unknown_knowledge_error

## 14. 输出结构

能力画像计算结果至少返回：

- studentId
- overallLevel
- overallScore
- knowledgeMastery
- abilityDimensions
- statistics
- updatedAt

接口仍使用统一外层响应：

{
  "code": 200,
  "message": "success",
  "data": {},
  "timestamp": "ISO 8601时间"
}

## 15. 当前状态

文档版本：v1.0

当前状态：规则草稿，供业务后端、前端和成员五联调评审。

数据库表结构和最终保存方式由成员三确认。
