from __future__ import annotations

from app.agents.base import BaseAgent
from app.agents.models import AgentIntent, AgentState


class InteractionAgent(BaseAgent):
    name = "InteractionAgent"
    action = "identify_intent_and_normalize_request"

    async def _run(self, state: AgentState) -> AgentState:
        message = " ".join(
            [
                str(state.dialogHistory[-1].get("content", "")) if state.dialogHistory else "",
                str(state.submission.get("sourceCode", ""))[:200],
            ]
        ).lower()

        if any(word in message for word in ["推荐", "练习", "下一题", "recommend"]):
            state.intent = AgentIntent.RECOMMEND_TASK
        elif any(word in message for word in ["复盘", "总结", "review"]):
            state.intent = AgentIntent.REVIEW_LEARNING
        elif any(word in message for word in ["继续提示", "下一步提示", "next hint"]):
            state.intent = AgentIntent.REQUEST_NEXT_HINT
        elif any(word in message for word in ["提示", "hint"]):
            state.intent = AgentIntent.REQUEST_HINT
        elif any(word in message for word in ["报错", "错误原因", "解释错误", "explain"]):
            state.intent = AgentIntent.EXPLAIN_ERROR
        elif "为什么" in message and state.submission.get("sourceCode"):
            state.intent = AgentIntent.EXPLAIN_ERROR
        elif state.submission.get("sourceCode"):
            state.intent = AgentIntent.DEBUG_CODE
        else:
            state.intent = AgentIntent.ASK_KNOWLEDGE

        state.currentHintLevel = max(1, min(int(state.currentHintLevel or 1), 5))
        if state.dialogHistory and state.dialogHistory[-1].get("role") != "student":
            state.dialogHistory.append({"role": "student", "content": ""})
        return state

    def output_summary(self, state: AgentState) -> str:
        return f"intent={state.intent}"
