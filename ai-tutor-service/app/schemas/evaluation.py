from pydantic import BaseModel, ConfigDict, Field

from app.schemas.enums import EvaluationStatus


class TestCaseResult(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="allow")

    test_case_id: str | None = Field(default=None, alias="testCaseId")
    status: str | None = None
    input: str | None = None
    expected_output: str | None = Field(default=None, alias="expectedOutput")
    actual_output: str | None = Field(default=None, alias="actualOutput")


class EvaluationResult(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="allow")

    evaluation_status: EvaluationStatus = Field(..., alias="evaluationStatus")
    score: float | None = None
    passed_count: int | None = Field(default=None, alias="passedCount")
    total_count: int | None = Field(default=None, alias="totalCount")
    execution_time: float | None = Field(default=None, alias="executionTime")
    memory_usage: float | None = Field(default=None, alias="memoryUsage")
    error_line: int | None = Field(default=None, alias="errorLine")
    error_message: str | None = Field(default=None, alias="errorMessage")
    actual_output: str | None = Field(default=None, alias="actualOutput")
    expected_output: str | None = Field(default=None, alias="expectedOutput")
    possible_error_type: str | None = Field(default=None, alias="possibleErrorType")
    related_knowledge_points: list[str] = Field(
        default_factory=list, alias="relatedKnowledgePoints"
    )
    test_case_results: list[TestCaseResult] = Field(
        default_factory=list, alias="testCaseResults"
    )
