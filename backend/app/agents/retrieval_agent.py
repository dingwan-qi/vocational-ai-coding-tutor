from __future__ import annotations

from app.agents.base import BaseAgent
from app.agents.knowledge_base import retrieve
from app.agents.models import AgentState
from app.services.client_service import service_client


class RetrievalAgent(BaseAgent):
    name = "RetrievalAgent"
    action = "retrieve_knowledge_and_recommend_tasks"

    async def _run(self, state: AgentState) -> AgentState:
        profile = state.studentProfile or {}
        level = profile.get("overallLevel") or profile.get("level") or "beginner"
        query = build_query(state)
        state.retrievedKnowledge = retrieve(query, level, limit=5)
        if not state.retrievedKnowledge:
            state.retrievedKnowledge = [
                {
                    "knowledgeId": "fallback_debug",
                    "title": "通用调试方法",
                    "topic": "调试方法",
                    "content": "先看测评状态，再比较实际输出和预期输出，最后定位语法、运行或逻辑问题。",
                    "source": "local-rag://fallback_debug",
                    "similarity": 0.1,
                }
            ]

        if not state.studentProfile:
            profile_data = await service_client.get_profile(state.studentId)
            if profile_data:
                state.studentProfile = profile_data

        if state.intent == "RECOMMEND_TASK":
            recommendations = await service_client.get_recommendations(state.studentId)
            state.studentProfile["recommendations"] = recommendations.get("recommendations", [])
        return state

    def output_summary(self, state: AgentState) -> str:
        return f"retrieved={len(state.retrievedKnowledge)}"


def build_query(state: AgentState) -> str:
    parts = [
        str(state.dialogHistory[-1].get("content", "")) if state.dialogHistory else "",
        str(state.task.get("title", "")),
        str(state.task.get("description", "")),
        str(state.evaluationResult.get("evaluationStatus", "")),
        str(state.evaluationResult.get("possibleErrorType", "")),
        str(state.evaluationResult.get("errorMessage", "")),
        str(state.evaluationResult.get("actualOutput", "")),
        str(state.evaluationResult.get("expectedOutput", "")),
        str(state.submission.get("sourceCode", ""))[:500],
    ]
    return " ".join(part for part in parts if part)
