from __future__ import annotations

from fastapi import APIRouter

from app.agents.models import AgentProcessRequest, AgentSessionCreate, AgentState
from app.agents.orchestrator import multi_agent_orchestrator
from app.agents.session_store import agent_session_store
from app.schemas.common import error, success

router = APIRouter(prefix="/api/agents", tags=["多Agent系统"])


@router.get("/health")
def health() -> dict:
    return success(
        {
            "service": "multi-agent-orchestrator",
            "status": "UP",
            "agents": [
                "InteractionAgent",
                "ControllerAgent",
                "CodeEvaluationAgent",
                "RetrievalAgent",
                "AnalysisTutorAgent",
            ],
            "stateGraph": "InteractionAgent -> ControllerAgent -> dynamic plan",
        }
    )


@router.post("/sessions")
def create_session(request: AgentSessionCreate) -> dict:
    state = AgentState(
        studentId=request.studentId,
        task=request.task,
        submission=request.submission,
        currentHintLevel=1,
    )
    agent_session_store.create(state)
    return success(state.model_dump(mode="json"))


@router.get("/sessions/{session_id}")
def get_session(session_id: str) -> dict:
    state = agent_session_store.get(session_id)
    if not state:
        return error(404, "Agent会话不存在")
    return success(state.model_dump(mode="json"))


@router.get("/sessions/{session_id}/trace")
def get_trace(session_id: str) -> dict:
    state = agent_session_store.get(session_id)
    if not state:
        return error(404, "Agent会话不存在")
    return success(
        {
            "sessionId": session_id,
            "agentPlan": state.agentPlan,
            "agentTrace": [trace.model_dump(mode="json") for trace in state.agentTrace],
        }
    )


@router.post("/process")
async def process(request: AgentProcessRequest) -> dict:
    state = await multi_agent_orchestrator.process(request)
    return success(multi_agent_orchestrator.to_response(state).model_dump(mode="json"))


@router.post("/sessions/{session_id}/continue")
async def continue_session(session_id: str, request: AgentProcessRequest) -> dict:
    request.sessionId = session_id
    state = await multi_agent_orchestrator.process(request)
    return success(multi_agent_orchestrator.to_response(state).model_dump(mode="json"))


@router.post("/sessions/{session_id}/reset")
def reset_session(session_id: str) -> dict:
    state = agent_session_store.reset(session_id)
    if not state:
        return error(404, "Agent会话不存在")
    return success(state.model_dump(mode="json"))
