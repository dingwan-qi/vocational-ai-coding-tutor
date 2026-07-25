from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, conint

from app.schemas.enums import StudentLevel
from app.schemas.evaluation import EvaluationResult
from app.schemas.submission import Submission
from app.schemas.task import Task


class StudentProfile(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    level: StudentLevel = StudentLevel.beginner
    current_hint_level: conint(ge=1, le=5) = Field(1, alias="currentHintLevel")
    previous_error_count: int = Field(0, alias="previousErrorCount")
    hint_count: int = Field(0, alias="hintCount")
    weak_knowledge_points: list[str] = Field(
        default_factory=list, alias="weakKnowledgePoints"
    )


class ConversationMessage(BaseModel):
    role: str
    content: str


class TutorContext(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="allow")

    previous_hints: list[str] = Field(default_factory=list, alias="previousHints")
    conversation_history: list[ConversationMessage] = Field(
        default_factory=list, alias="conversationHistory"
    )
    student_question: str = Field("", alias="studentQuestion")
    attempt_count: int = Field(1, alias="attemptCount")
    initial_source_code: str | None = Field(default=None, alias="initialSourceCode")
    completed_after_hint_level: int | None = Field(
        default=None, alias="completedAfterHintLevel"
    )


class TutorRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    student_id: str = Field(..., alias="studentId")
    task: Task
    submission: Submission
    evaluation_result: EvaluationResult = Field(..., alias="evaluationResult")
    student_profile: StudentProfile = Field(..., alias="studentProfile")
    context: TutorContext = Field(default_factory=TutorContext)


def now_timestamp() -> str:
    return datetime.now().replace(microsecond=0).isoformat()


def success_response(data: Any) -> dict[str, Any]:
    return {
        "code": 200,
        "message": "success",
        "data": data,
        "timestamp": now_timestamp(),
    }


def error_response(code: int, message: str) -> dict[str, Any]:
    return {
        "code": code,
        "message": message,
        "data": None,
        "timestamp": now_timestamp(),
    }
