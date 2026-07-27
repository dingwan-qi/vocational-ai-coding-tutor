# 成员五接口测试用例 v1.0

## 1. 文档目的

本文档用于测试成员五负责的能力画像、个性化推荐、教师分析及画像计算功能。

当前测试对象包括：

- GET /api/profiles/{studentId}
- GET /api/recommendations/{studentId}
- GET /api/teacher/analysis
- 能力画像计算服务
- 推荐计算服务

统一响应结构：

```json
{
  "code": 200,
  "message": "success",
  "data": {},
  "timestamp": "ISO 8601时间"
}
```

## 2. 状态码约定

| 状态码 | 使用场景 |
|---:|---|
| 200 | 请求成功 |
| 400 | 参数之间存在业务逻辑冲突 |
| 404 | 学生或资源不存在 |
| 422 | 参数缺失、类型错误或固定值非法 |
| 500 | 服务内部异常 |

## 3. 能力画像查询测试

接口：

`GET /api/profiles/{studentId}`

| 编号 | 测试场景 | 输入 | 预期状态码 | 预期结果 |
|---|---|---|---:|---|
| M5-PROFILE-001 | 查询存在的学生 | studentId=stu_001 | 200 | 返回学生能力画像 |
| M5-PROFILE-002 | 查询不存在的学生 | studentId=stu_999 | 404 | message说明学生画像不存在 |
| M5-PROFILE-003 | studentId为空 | 请求路径缺少studentId | 404 | 路由不匹配 |
| M5-PROFILE-004 | overallLevel固定值检查 | 返回能力画像 | 200 | 只能为beginner、intermediate或advanced |
| M5-PROFILE-005 | overallScore范围检查 | 返回能力画像 | 200 | 必须为0～100 |
| M5-PROFILE-006 | 知识点结构检查 | 返回knowledgeMastery | 200 | 同时包含knowledgePointId和knowledgePointName |
| M5-PROFILE-007 | 六项能力维度检查 | 返回abilityDimensions | 200 | 六个字段完整且得分均为0～100 |
| M5-PROFILE-008 | 无学习数据学生 | 新注册学生 | 200 | 返回空knowledgeMastery，并标记暂无足够数据 |

## 4. 推荐结果查询测试

接口：

`GET /api/recommendations/{studentId}`

| 编号 | 测试场景 | 输入 | 预期状态码 | 预期结果 |
|---|---|---|---:|---|
| M5-REC-001 | 正常查询推荐 | studentId=stu_001 | 200 | 返回推荐列表 |
| M5-REC-002 | 学生不存在 | studentId=stu_999 | 404 | 返回资源不存在 |
| M5-REC-003 | priority排序 | 存在多条推荐 | 200 | 按priority从小到大排列 |
| M5-REC-004 | priority类型检查 | 返回推荐数据 | 200 | priority为大于等于1的整数 |
| M5-REC-005 | difficulty固定值检查 | 返回推荐数据 | 200 | 只能为basic、practice或advanced |
| M5-REC-006 | 知识点结构检查 | 返回推荐题目 | 200 | 每个知识点同时包含ID和名称 |
| M5-REC-007 | 推荐原因检查 | 返回推荐题目 | 200 | 每条推荐都包含非空reason |
| M5-REC-008 | 无薄弱知识点 | 学生各知识点掌握度较高 | 200 | 返回拓展练习或priority=5的一般练习 |
| M5-REC-009 | 无能力画像数据 | 新学生 | 200 | 返回基础题并说明数据不足 |
| M5-REC-010 | 避免重复推荐 | 最近已连续推荐相同题目 | 200 | 新结果不再重复该题 |
| M5-REC-011 | 已满分题目处理 | completedTaskIds含满分题目 | 200 | 降低原题优先级或推荐更高难度题 |
| M5-REC-012 | 禁用题目过滤 | candidateTasks包含enabled=false | 200 | 禁用题目不出现在结果中 |
| M5-REC-013 | phase2过滤 | 第一阶段请求 | 200 | phase2题目不进入结果 |
| M5-REC-014 | 推荐数量检查 | 候选题充足 | 200 | 默认最多返回5道且taskId不重复 |

## 5. 教师分析接口测试

接口：

`GET /api/teacher/analysis`

查询参数：

- classId：必填
- courseId：选填
- startTime：选填
- endTime：选填

| 编号 | 测试场景 | 输入 | 预期状态码 | 预期结果 |
|---|---|---|---:|---|
| M5-TEACHER-001 | 只传classId | classId=class_001 | 200 | 返回该班级总体分析 |
| M5-TEACHER-002 | 同时传courseId | classId和courseId | 200 | 返回指定课程分析 |
| M5-TEACHER-003 | 传完整时间范围 | startTime和endTime合法 | 200 | 返回指定时间范围数据 |
| M5-TEACHER-004 | 缺少classId | 不传classId | 422 | 返回参数缺失错误 |
| M5-TEACHER-005 | classId为空字符串 | classId为空 | 422 | 拒绝请求 |
| M5-TEACHER-006 | 时间顺序错误 | startTime晚于endTime | 400 | 返回时间范围错误 |
| M5-TEACHER-007 | 时间格式错误 | startTime=abc | 422 | 返回时间格式错误 |
| M5-TEACHER-008 | 只传startTime | 不传endTime | 400 | 要求时间参数同时传递 |
| M5-TEACHER-009 | 只传endTime | 不传startTime | 400 | 要求时间参数同时传递 |
| M5-TEACHER-010 | 班级不存在 | classId=class_999 | 404 | 返回班级不存在 |
| M5-TEACHER-011 | 等级分布检查 | 正常请求 | 200 | 只包含beginner、intermediate、advanced |
| M5-TEACHER-012 | 错误类型检查 | 返回commonErrors | 200 | possibleErrorType均为固定值 |
| M5-TEACHER-013 | 提示等级检查 | 返回hintLevelUsage | 200 | hintLevel只能为1～5 |
| M5-TEACHER-014 | 薄弱知识点检查 | 返回weakKnowledgePoints | 200 | 同时包含知识点ID和名称 |
| M5-TEACHER-015 | 空班级分析 | 班级存在但无学生数据 | 200 | 统计值为0，数组为空，不报500 |

## 6. 能力画像计算测试

内部计算服务的正式路径由成员三和成员五确认。

| 编号 | 测试场景 | 输入 | 预期结果 |
|---|---|---|---|
| M5-CALC-001 | 首次学习知识点 | 无历史掌握度 | 掌握度等于本次有效得分 |
| M5-CALC-002 | 已有历史掌握度 | 历史70，本次有效得分40 | 使用70%历史和30%本次更新 |
| M5-CALC-003 | basic难度 | difficulty=basic | 难度系数为1.00 |
| M5-CALC-004 | practice难度 | difficulty=practice | 难度系数为1.05 |
| M5-CALC-005 | advanced难度 | difficulty=advanced | 难度系数为1.10 |
| M5-CALC-006 | 首次提交 | submissionCount=1 | 提交系数为1.00 |
| M5-CALC-007 | 四次以上提交 | submissionCount=4 | 提交系数为0.85 |
| M5-CALC-008 | 未使用提示 | hintCount=0 | 提示系数为1.00 |
| M5-CALC-009 | 使用五级提示 | highestHintLevel=5 | 提示系数为0.70 |
| M5-CALC-010 | 得分超过100 | 加权结果大于100 | 最终限制为100 |
| M5-CALC-011 | 得分低于0 | 非法输入 | 拒绝计算 |
| M5-CALC-012 | difficulty非法 | difficulty=easy | 拒绝计算 |
| M5-CALC-013 | hintLevel非法 | highestHintLevel=6 | 拒绝计算 |
| M5-CALC-014 | knowledgePoints为空 | 空数组 | 拒绝计算 |
| M5-CALC-015 | possibleErrorType非法 | 非固定值 | 转为unknown_knowledge_error |
| M5-CALC-016 | 重复submissionId | 同一提交调用两次 | 不重复累计和更新 |
| M5-CALC-017 | 多知识点题目 | 关联多个知识点 | 本次有效得分作用于所有关联知识点 |
| M5-CALC-018 | 无某能力维度数据 | 无前端学习记录 | 返回0并标记暂无足够数据 |

## 7. 推荐计算测试

| 编号 | 测试场景 | 输入条件 | 预期结果 |
|---|---|---|---|
| M5-RULE-001 | 严重薄弱知识点 | masteryScore=30 | priority=1 |
| M5-RULE-002 | 薄弱知识点 | masteryScore=50 | priority=2 |
| M5-RULE-003 | 需要巩固 | masteryScore=70 | priority=3 |
| M5-RULE-004 | 已较好掌握 | masteryScore=85 | priority=4 |
| M5-RULE-005 | 无学习数据 | 无画像数据 | priority=5基础练习 |
| M5-RULE-006 | 连续三次同类错误 | 同一错误出现3次 | priority=1 |
| M5-RULE-007 | 前置知识点不足 | 前置掌握度低于60 | 先推荐前置知识点 |
| M5-RULE-008 | advanced学生局部薄弱 | overallLevel=advanced，局部得分32 | 仍推荐该知识点basic题 |
| M5-RULE-009 | beginner学生 | overallLevel=beginner | 优先basic，不主动推荐advanced |
| M5-RULE-010 | 满分通过原题 | 已满分通过 | 推荐更高难度同知识点题 |
| M5-RULE-011 | 候选题不足5道 | 只有3道有效题 | 返回3道，不重复凑数 |
| M5-RULE-012 | 相同priority | 多道题priority相同 | 按掌握度、错误次数等规则排序 |

## 8. 安全测试

| 编号 | 测试内容 | 预期结果 |
|---|---|---|
| M5-SEC-001 | 学生查询题目数据 | 不返回standardAnswer |
| M5-SEC-002 | 学生查询题目数据 | 不返回isHidden=true测试内容 |
| M5-SEC-003 | 非教师访问教师分析 | 返回403或无权限 |
| M5-SEC-004 | studentId越权访问 | 只能查看本人画像和推荐 |
| M5-SEC-005 | 错误信息检查 | 不泄露数据库连接和服务器路径 |

## 9. 验收标准

成员五功能达到以下条件后可进入联调验收：

1. 所有正常测试用例通过；
2. 所有必填参数能够校验；
3. 所有固定值符合规范；
4. 推荐结果按priority排序；
5. 重复submissionId不会重复计算；
6. standardAnswer和隐藏测试不会返回学生端；
7. 教师分析统计字段完整；
8. 所有接口使用统一响应结构；
9. 异常请求不会造成服务崩溃；
10. 测试结果有记录并可追踪。

## 10. 当前状态

文档版本：v1.0

当前状态：测试用例草稿，供成员五、业务后端、前端和测试人员联调使用。
