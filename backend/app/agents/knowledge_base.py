from __future__ import annotations

import math
import re
from collections import Counter
from typing import Any


KNOWLEDGE_ITEMS: list[dict[str, Any]] = [
    {
        "id": "python_syntax_colon",
        "title": "Python if/for/while 语句需要冒号",
        "topic": "Python语法",
        "level": "beginner",
        "keywords": ["python", "if", "for", "while", "冒号", "SyntaxError", "expected ':'"],
        "content": "Python 的 if、for、while、def 等语句行尾必须写冒号。缺少冒号会在运行前触发 SyntaxError。",
    },
    {
        "id": "boundary_ge",
        "title": "边界条件要确认是否包含等于",
        "topic": "循环和条件",
        "level": "beginner",
        "keywords": ["60", "85", "边界", ">=", "及格", "优秀", "boundary"],
        "content": "题目写“大于等于”时，条件应使用 >=。如果写成 >，刚好等于边界值的数据会被漏掉。",
    },
    {
        "id": "average_divisor",
        "title": "平均值应除以真实数量",
        "topic": "调试方法",
        "level": "beginner",
        "keywords": ["average", "平均", "n-1", "除数", "人数"],
        "content": "计算平均值时，总和应除以数据个数 n。除以 n-1 会让结果偏大，单个学生时还会除零。",
    },
    {
        "id": "list_sort_none",
        "title": "list.sort 会原地排序并返回 None",
        "topic": "列表与字符串",
        "level": "beginner",
        "keywords": ["sort", "sorted", "None", "列表", "排序"],
        "content": "list.sort(reverse=True) 会修改原列表并返回 None。如果需要得到排序后的列表，可以使用 sorted(scores, reverse=True)。",
    },
    {
        "id": "python_range",
        "title": "range 右边界不包含",
        "topic": "循环和条件",
        "level": "beginner",
        "keywords": ["range", "循环", "右边界", "n+1", "loop_boundary"],
        "content": "range(1, n) 会生成 1 到 n-1，不包含 n。要包含 n，通常写 range(1, n + 1)。",
    },
    {
        "id": "java_basic_io",
        "title": "Java 基础输入输出",
        "topic": "Java基础",
        "level": "beginner",
        "keywords": ["java", "Scanner", "System.out", "输入", "输出"],
        "content": "Java 控制台题通常使用 Scanner 读取输入，使用 System.out.println 输出结果。类名需要和 public class 名称一致。",
    },
    {
        "id": "sql_select",
        "title": "SQL 基础查询",
        "topic": "SQL基础",
        "level": "beginner",
        "keywords": ["sql", "select", "from", "where", "join", "数据库"],
        "content": "SQL 查询需要明确 SELECT 列、FROM 表和过滤条件。字段或表不存在时会执行失败。",
    },
    {
        "id": "debug_by_test_case",
        "title": "根据测试用例定位错误",
        "topic": "调试方法",
        "level": "beginner",
        "keywords": ["测试用例", "实际输出", "预期输出", "debug", "调试"],
        "content": "调试时先比较实际输出和预期输出，再反推是哪一类规则没有满足。边界数据通常最容易暴露逻辑错误。",
    },
]


def tokenize(text: str) -> list[str]:
    return re.findall(r"[A-Za-z_][A-Za-z0-9_]*|[\u4e00-\u9fff]+|\d+", text.lower())


def retrieve(query: str, student_level: str = "beginner", limit: int = 5) -> list[dict[str, Any]]:
    query_tokens = Counter(tokenize(query))
    if not query_tokens:
        return []

    scored: list[tuple[float, dict[str, Any]]] = []
    for item in KNOWLEDGE_ITEMS:
        source_text = " ".join(
            [item["title"], item["topic"], item["content"], " ".join(item["keywords"])]
        )
        item_tokens = Counter(tokenize(source_text))
        dot = sum(query_tokens[token] * item_tokens.get(token, 0) for token in query_tokens)
        norm_q = math.sqrt(sum(value * value for value in query_tokens.values()))
        norm_i = math.sqrt(sum(value * value for value in item_tokens.values()))
        similarity = dot / (norm_q * norm_i) if norm_q and norm_i else 0.0
        keyword_bonus = sum(1 for keyword in item["keywords"] if keyword.lower() in query.lower()) * 0.08
        level_bonus = 0.05 if item.get("level") == student_level else 0
        score = min(similarity + keyword_bonus + level_bonus, 1.0)
        if score > 0:
            scored.append((score, item))

    dedup: dict[str, dict[str, Any]] = {}
    for score, item in sorted(scored, key=lambda pair: pair[0], reverse=True):
        if item["id"] in dedup:
            continue
        dedup[item["id"]] = {
            "knowledgeId": item["id"],
            "title": item["title"],
            "topic": item["topic"],
            "content": item["content"],
            "source": f"local-rag://{item['id']}",
            "similarity": round(score, 3),
        }
        if len(dedup) >= limit:
            break
    return list(dedup.values())
