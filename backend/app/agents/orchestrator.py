from __future__ import annotations

from app.agents.analysis_agent import AnalysisTutorAgent
from app.agents.controller_agent import ControllerAgent
from app.agents.evaluation_agent import CodeEvaluationAgent
from app.agents.interaction_agent import InteractionAgent
from app.agents.models import AgentProcessRequest, AgentProcessResponse, AgentState
from app.agents.retrieval_agent import RetrievalAgent
from app.agents.session_store import agent_session_store


class MultiAgentOrchestrator:
    def __init__(self) -> None:
        self.interaction_agent = InteractionAgent()
        self.controller_agent = ControllerAgent()
        self.agents = {
            "CodeEvaluationAgent": CodeEvaluationAgent(),
            "RetrievalAgent": RetrievalAgent(),
            "AnalysisTutorAgent": AnalysisTutorAgent(),
        }

    async def process(self, request: AgentProcessRequest) -> AgentState:
        state = self._load_or_create_state(request)
        state.dialogHistory.append({"role": "student", "content": request.message})
        state.task = request.task or state.task
        state.submission = request.submission or state.submission
        state.studentProfile = request.studentProfile or state.studentProfile
        state.currentHintLevel = request.currentHintLevel or state.currentHintLevel or 1
        state.codeVersion += 1 if request.submission.get("sourceCode") else 0

        state = await self.interaction_agent.run(state)
        state = await self.controller_agent.run(state)

        visited: set[str] = set()
        for agent_name in state.agentPlan:
            if agent_name in visited:
                state.retryCount += 1
                continue
            visited.add(agent_name)
            agent = self.agents.get(agent_name)
            if agent:
                state = await agent.run(state)

        state.dialogHistory.append(
            {
                "role": "assistant",
                "content": state.finalResponse.get("hint") or state.finalResponse.get("diagnosis") or "",
            }
        )
        agent_session_store.save(state)
        return state

    def _load_or_create_state(self, request: AgentProcessRequest) -> AgentState:
        if request.sessionId:
            existing = agent_session_store.get(request.sessionId)
            if existing:
                return existing
        state = AgentState(
            studentId=request.studentId,
            task=request.task,
            submission=request.submission,
            currentHintLevel=request.currentHintLevel,
            dialogHistory=request.dialogHistory.copy(),
            studentProfile=request.studentProfile,
        )
        agent_session_store.create(state)
        return state

    def to_response(self, state: AgentState) -> AgentProcessResponse:
        return AgentProcessResponse(
            session={
                "sessionId": state.sessionId,
                "studentId": state.studentId,
                "codeVersion": state.codeVersion,
                "currentHintLevel": state.currentHintLevel,
                "createdAt": state.createdAt,
                "updatedAt": state.updatedAt,
            },
            intent=state.intent,
            agentPlan=state.agentPlan,
            agentTrace=state.agentTrace,
            evaluationResult=state.evaluationResult,
            retrievedKnowledge=state.retrievedKnowledge,
            aiHint=state.finalResponse,
            nextSuggestion=state.finalResponse.get("nextSuggestion", ""),
            finalResponse=state.finalResponse,
        )


multi_agent_orchestrator = MultiAgentOrchestrator()
