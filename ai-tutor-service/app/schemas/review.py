from pydantic import BaseModel, ConfigDict, Field

from app.schemas.enums import TaskType


class ReviewData(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    summary: str
    mastered_knowledge_points: list[str] = Field(
        default_factory=list, alias="masteredKnowledgePoints"
    )
    weak_knowledge_points: list[str] = Field(
        default_factory=list, alias="weakKnowledgePoints"
    )
    error_cause: str = Field("", alias="errorCause")
    hint_count: int = Field(0, alias="hintCount")
    completed_after_hint_level: int | None = Field(
        default=None, alias="completedAfterHintLevel"
    )
    independent_completion: bool = Field(False, alias="independentCompletion")
    learning_suggestion: str = Field("", alias="learningSuggestion")
    recommended_task_type: TaskType = Field(..., alias="recommendedTaskType")
    recommended_difficulty: str = Field("basic", alias="recommendedDifficulty")
