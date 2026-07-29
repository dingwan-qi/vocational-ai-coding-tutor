from __future__ import annotations

from app.agents.base import BaseAgent
from app.agents.models import AgentIntent, AgentState


class ControllerAgent(BaseAgent):
    name = "ControllerAgent"
    action = "build_dynamic_agent_plan"

    async def _run(self, state: AgentState) -> AgentState:
        intent = state.intent or AgentIntent.ASK_KNOWLEDGE
        plan: list[str] = []

        if intent in {
            AgentIntent.DEBUG_CODE,
            AgentIntent.EXPLAIN_ERROR,
            AgentIntent.REQUEST_HINT,
        }:
            plan = ["CodeEvaluationAgent", "RetrievalAgent", "AnalysisTutorAgent"]
        elif intent == AgentIntent.REQUEST_NEXT_HINT:
            if state.submission.get("sourceCode"):
                plan = ["CodeEvaluationAgent", "RetrievalAgent", "AnalysisTutorAgent"]
            else:
                plan = ["RetrievalAgent", "AnalysisTutorAgent"]
        elif intent == AgentIntent.ASK_KNOWLEDGE:
            plan = ["RetrievalAgent", "AnalysisTutorAgent"]
        elif intent == AgentIntent.REVIEW_LEARNING:
            plan = ["RetrievalAgent", "AnalysisTutorAgent"]
        elif intent == AgentIntent.RECOMMEND_TASK:
            plan = ["RetrievalAgent", "AnalysisTutorAgent"]

        state.agentPlan = plan
        return state

    def output_summary(self, state: AgentState) -> str:
        return " -> ".join(state.agentPlan)
