# 成员五正式数据 v1.0.0

## 文件

- `knowledge_points_v1.0.0.json`
- `question_bank_phase1_v1.0.0.json`
- `validate_formal_data.py`

## 正式标准

- `hintLevel`：整数1～5
- `difficulty`：`basic`、`practice`、`advanced`
- `overallLevel`：`beginner`、`intermediate`、`advanced`
- `priority`：整数，1为最高优先级
- `knowledgePoints`：同时传知识点ID和名称
- `testCases`：只包含`caseId`、`input`、`expectedOutput`、`score`、`isHidden`
- `possibleErrorType`：使用已确认的17个固定值
- 教师分析接口：`GET /api/teacher/analysis`
- 能力画像：成员五计算，业务后端统一保存

## 数据统计

- 知识点：297个
- 题目：34道
- 测试用例：136组

## 校验

在本目录运行：

```powershell
python .\validate_formal_data.py
```

预期：

```text
知识点总数：297
题目总数：34
测试用例总数：136
错误数量：0
```

## 安全要求

`standardAnswer`以及`isHidden=true`的测试用例不得返回学生端。
