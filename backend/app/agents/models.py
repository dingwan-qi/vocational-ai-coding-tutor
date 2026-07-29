from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field


class AgentIntent(str, Enum):
    DEBUG_CODE = "DEBUG_CODE"
    ASK_KNOWLEDGE = "ASK_KNOWLEDGE"
    REQUEST_HINT = "REQUEST_HINT"
    REQUEST_NEXT_HINT = "REQUEST_NEXT_HINT"
    EXPLAIN_ERROR = "EXPLAIN_ERROR"
    REVIEW_LEARNING = "REVIEW_LEARNING"
    RECOMMEND_TASK = "RECOMMEND_TASK"


class TraceStatus(str, Enum):
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    DEGRADED = "DEGRADED"
    SKIPPED = "SKIPPED"


class AgentTrace(BaseModel):
    traceId: str = Field(default_factory=lambda: f"trace_{uuid4().hex[:12]}")
    agentName: str
    action: str
    status: TraceStatus = TraceStatus.SUCCESS
    startedAt: str
    finishedAt: str
    durationMs: int = 0
    inputSummary: str = ""
    outputSummary: str = ""
    retryCount: int = 0
    errorMessage: str | None = None


class AgentProcessRequest(BaseModel):
    sessionId: str | None = None
    studentId: str = "5"
    message: str = ""
    task: dict[str, Any] = Field(default_factory=dict)
    submission: dict[str, Any] = Field(default_factory=dict)
    studentProfile: dict[str, Any] = Field(default_factory=dict)
    currentHintLevel: int = 1
    dialogHistory: list[dict[str, Any]] = Field(default_factory=list)
    runEvaluation: bool = True


class AgentSessionCreate(BaseModel):
    studentId: str = "5"
    task: dict[str, Any] = Field(default_factory=dict)
    submission: dict[str, Any] = Field(default_factory=dict)


class AgentState(BaseModel):
    sessionId: str = Field(default_factory=lambda: f"agent_session_{uuid4().hex[:12]}")
    studentId: str = "5"
    intent: AgentIntent | None = None
    task: dict[str, Any] = Field(default_factory=dict)
    submission: dict[str, Any] = Field(default_factory=dict)
    codeVersion: int = 1
    dialogHistory: list[dict[str, Any]] = Field(default_factory=list)
    currentHintLevel: int = 0
    evaluationResult: dict[str, Any] = Field(default_factory=dict)
    retrievedKnowledge: list[dict[str, Any]] = Field(default_factory=list)
    studentProfile: dict[str, Any] = Field(default_factory=dict)
    agentPlan: list[str] = Field(default_factory=list)
    agentTrace: list[AgentTrace] = Field(default_factory=list)
    retryCount: int = 0
    finalResponse: dict[str, Any] = Field(default_factory=dict)
    internalVerification: dict[str, Any] = Field(default_factory=dict)
    createdAt: str = Field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))
    updatedAt: str = Field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))

    def touch(self) -> None:
        self.updatedAt = datetime.now().isoformat(timespec="seconds")


class AgentProcessResponse(BaseModel):
    session: dict[str, Any]
    intent: AgentIntent | None
    agentPlan: list[str]
    agentTrace: list[AgentTrace]
    evaluationResult: dict[str, Any]
    retrievedKnowledge: list[dict[str, Any]]
    aiHint: dict[str, Any]
    nextSuggestion: str
    finalResponse: dict[str, Any]
