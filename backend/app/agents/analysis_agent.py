from __future__ import annotations

from app.agents.base import BaseAgent
from app.agents.models import AgentIntent, AgentState


class AnalysisTutorAgent(BaseAgent):
    name = "AnalysisTutorAgent"
    action = "analyze_and_generate_guided_response"

    async def _run(self, state: AgentState) -> AgentState:
        hint_level = max(1, min(int(state.currentHintLevel or 1), 5))
        evaluation = state.evaluationResult or {}
        knowledge = state.retrievedKnowledge or []
        intent = state.intent or AgentIntent.ASK_KNOWLEDGE

        if intent == AgentIntent.REVIEW_LEARNING:
            final = build_review(state)
        elif intent == AgentIntent.RECOMMEND_TASK:
            final = build_recommendation(state)
        elif intent == AgentIntent.ASK_KNOWLEDGE:
            final = build_knowledge_answer(state)
        else:
            final = build_hint(evaluation, knowledge, hint_level, state.internalVerification)

        final["hintLevel"] = hint_level
        final["shouldShowCode"] = hint_level >= 5
        if hint_level < 5:
            final.pop("referenceCode", None)
        state.finalResponse = final
        return state

    def output_summary(self, state: AgentState) -> str:
        return f"hintLevel={state.finalResponse.get('hintLevel')}, showCode={state.finalResponse.get('shouldShowCode')}"


def build_hint(
    evaluation: dict,
    knowledge: list[dict],
    hint_level: int,
    internal_verification: dict,
) -> dict:
    status = evaluation.get("evaluationStatus") or "UNKNOWN"
    error_type = evaluation.get("possibleErrorType") or evaluation.get("errorType") or status
    actual = evaluation.get("actualOutput", "")
    expected = evaluation.get("expectedOutput", "")
    first_knowledge = knowledge[0] if knowledge else {}

    if hint_level == 1:
        hint = "先不要直接大范围修改，先判断本次问题属于语法、运行还是逻辑错误。"
        if status == "COMPILE_ERROR":
            hint = "程序还没有真正运行起来，先检查报错行附近的语法符号，例如 if 语句末尾是否缺少冒号。"
        elif actual or expected:
            hint = "程序可以运行，但输出和预期不同，请优先比较循环边界、条件判断、平均值分母和排序结果。"
    elif hint_level == 2:
        hint = first_knowledge.get("content") or "把错误信息和相关知识点对应起来，再逐项检查。"
    elif hint_level == 3:
        hint = f"可能问题类型是 {error_type}。请重点检查错误行、条件判断符号、平均值除数或排序语句。"
    elif hint_level == 4:
        hint = "可以做局部修改：检查 if 语句末尾冒号、>= 边界、平均值除数 n，以及 sort 是否返回 None。"
    else:
        hint = "完整思路：先修语法，再修及格和优秀人数的边界条件，再修平均值分母，最后用 sorted 得到降序成绩列表。"

    return {
        "title": "多Agent辅导结果",
        "diagnosis": f"测评状态：{status}；可能错误类型：{error_type}。",
        "hint": hint,
        "guidingQuestion": "这次错误是程序没有运行起来，还是运行后输出不符合预期？",
        "retrievalBasis": [
            {
                "title": item.get("title"),
                "source": item.get("source"),
                "similarity": item.get("similarity"),
            }
            for item in knowledge
        ],
        "internalVerification": {
            "candidateFixGenerated": internal_verification.get("candidateFixGenerated", False),
            "candidateFixReturnedToStudent": False,
            "verifiedStatus": internal_verification.get("verifiedStatus"),
            "verifiedScore": internal_verification.get("verifiedScore"),
            "changedConcepts": internal_verification.get("changedConcepts", []),
        },
        "nextSuggestion": "根据当前提示修改后再次提交，让代码评测Agent重新运行测试点。",
    }


def build_knowledge_answer(state: AgentState) -> dict:
    items = state.retrievedKnowledge
    content = items[0]["content"] if items else "可以先从测评结果和知识点开始定位问题。"
    return {
        "title": "知识点说明",
        "diagnosis": "本次请求被识别为知识提问，因此跳过代码测评。",
        "hint": content,
        "guidingQuestion": "你可以把具体题目或报错贴出来，我会继续按Agent流程分析。",
        "retrievalBasis": items,
        "nextSuggestion": "如果要调试代码，请提交代码和测试用例。",
    }


def build_review(state: AgentState) -> dict:
    profile = state.studentProfile or {}
    evaluation = state.evaluationResult or {}
    weak = profile.get("weakKnowledgePoints", [])
    return {
        "title": "学习复盘",
        "diagnosis": f"本次最近测评状态为 {evaluation.get('evaluationStatus', '未测评')}。",
        "hint": "复盘重点是把错误类型、知识点和修改动作对应起来。",
        "summary": {
            "overallLevel": profile.get("overallLevel", "beginner"),
            "weakKnowledgePoints": weak,
            "score": evaluation.get("score"),
        },
        "nextSuggestion": "优先练习薄弱知识点对应的基础题，再做进阶题。",
    }


def build_recommendation(state: AgentState) -> dict:
    recommendations = (state.studentProfile or {}).get("recommendations", [])
    return {
        "title": "个性化练习推荐",
        "diagnosis": "检索Agent结合学生画像和已发布题目生成推荐。",
        "hint": "优先做 priority 数字最小的题目。",
        "recommendations": recommendations,
        "nextSuggestion": "完成推荐题后再次提交，系统会更新画像。",
    }
