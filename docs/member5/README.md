# 成员五知识点目录草稿

## 文件说明

knowledge_points_full_draft.json 是项目知识点目录草稿，主要用于：

- 题库知识点标签
- 测评结果知识点关联
- AI错误诊断
- 学生能力画像
- 个性化练习推荐
- 教师端知识点统计

## 当前状态

当前版本为 draft，仅用于小组审核，暂不作为最终生产数据。

## 请重点审核

1. knowledgePointId 命名是否合理；
2. 知识点分类是否完整；
3. prerequisites 前置知识点是否合理；
4. relatedErrorTypes 是否能与 possibleErrorType 统一；
5. learningStage 固定值是否合适；
6. taskTypes 和 languages 是否满足各模块需要；
7. phase1 与 phase2 的划分是否合理。

## 后续处理

审核完成后，将根据意见修改内容，并更新为正式 v1.0 版本。
