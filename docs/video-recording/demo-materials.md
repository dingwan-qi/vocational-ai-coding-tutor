# 视频演示材料

## 1. 演示题目

题目名称：学生成绩分析程序。
题目要求：输入学生人数 n，下一行输入 n 个整数成绩，输出平均分、最高分、及格人数、优秀人数和成绩降序排序。

## 2. 第一版错误代码

预期结果：真实测评接口返回 `COMPILE_ERROR`，得分 0，通过 0/6，错误信息为 Python 语法检查失败。

```python
n = int(input())
scores = list(map(int, input().split()))

total = 0
pass_count = 0
excellent_count = 0

for score in scores:
    total += score

    if score > 60:
        pass_count += 1

    if score > 85
        excellent_count += 1

average = total / (n - 1)
sorted_scores = scores.sort(reverse=True)

print(f"{average:.2f}")
print(max(scores))
print(pass_count)
print(excellent_count)
print(*sorted_scores)

```

包含的问题：

- `if score > 85` 缺少冒号；
- `score > 60` 没有包含 60；
- `score > 85` 没有包含 85；
- `average = total / (n - 1)` 除数错误；
- `scores.sort(reverse=True)` 返回 None。

## 3. 修改后的第二版代码

预期结果：真实测评接口返回 `RUNTIME_ERROR`，因为 `sorted_scores = scores.sort(...)` 得到 None，后面 `print(*sorted_scores)` 会报运行错误。

```python
def solution():
    n = int(input().strip())
    scores = list(map(int, input().split()))

    total = 0
    pass_count = 0
    excellent_count = 0

    for score in scores:
        total += score
        if score > 60:
            pass_count += 1
        if score > 85:
            excellent_count += 1

    average = total / (n - 1)
    sorted_scores = scores.sort(reverse=True)

    print(f"{average:.2f}")
    print(max(scores))
    print(pass_count)
    print(excellent_count)
    print(*sorted_scores)

if __name__ == "__main__":
    solution()

```

## 4. 最终正确代码

预期结果：真实测评接口返回 `ACCEPTED`，得分 100，通过 6/6。

```python
def solution():
    n = int(input().strip())
    scores = list(map(int, input().split()))

    average = sum(scores) / n
    max_score = max(scores)
    pass_count = sum(1 for score in scores if score >= 60)
    excellent_count = sum(1 for score in scores if score >= 85)
    sorted_scores = sorted(scores, reverse=True)

    print(f"{average:.2f}")
    print(max_score)
    print(pass_count)
    print(excellent_count)
    print(*sorted_scores)

if __name__ == "__main__":
    solution()

```

## 5. 每次提交预期结果

| 版本 | 预期状态 | 分数 | 通过情况 | 说明 |
|---|---|---:|---|---|
| 第一版错误代码 | COMPILE_ERROR | 0 | 0/6 | 缺少冒号导致语法检查失败 |
| 第二版代码 | RUNTIME_ERROR | 0 | 0/6 | `list.sort()` 返回 None |
| 正确代码 | ACCEPTED | 100 | 6/6 | 公开和隐藏测试点全部通过 |

## 6. 知识提问文本

```text
Python中的range(1, n)为什么不包含n？
```

用于证明动态路由：该请求没有代码，因此执行计划应为 `RetrievalAgent -> AnalysisTutorAgent`，跳过 `CodeEvaluationAgent`。

## 7. 下一层提示文本

```text
请继续给下一层提示。
```

正式录制时建议直接在 AgentDemo 页面把提示等级切换到 2，再点击“运行示例”。

## 8. 推荐或复盘请求文本

```text
请根据我的错误推荐下一道练习题。
```

如果时间紧，推荐/复盘不放入主视频，只展示学习画像或成员五健康接口。

## 9. 测试用例说明

演示题使用 6 个测试点，总分 100。其中 5 个公开测试点用于展示输入输出，1 个隐藏测试点用于防止学生只针对公开样例硬编码。

公开测试点覆盖：

- 普通多人成绩；
- 只有一个学生；
- 60 分边界；
- 85 分边界；
- 全部满分。

## 10. 隐藏测试点不能展示的内容

视频中不要展示隐藏测试点的输入、预期输出和实际输出。可以只说“还有 1 个隐藏测试点，用于验证边界和综合情况”。
