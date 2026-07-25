from pydantic import BaseModel, ConfigDict, Field


class DiagnosisData(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    diagnosis: str
    error_type: str = Field(..., alias="errorType")
    knowledge_points: list[str] = Field(default_factory=list, alias="knowledgePoints")
    possible_location: str = Field("", alias="possibleLocation")
    thinking_direction: str = Field("", alias="thinkingDirection")
    learning_suggestion: str = Field("", alias="learningSuggestion")
