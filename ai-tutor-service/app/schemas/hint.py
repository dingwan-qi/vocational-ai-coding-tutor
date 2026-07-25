from pydantic import BaseModel, ConfigDict, Field


class HintData(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    hint_level: int = Field(..., alias="hintLevel")
    hint: str
    question: str
    should_show_code: bool = Field(False, alias="shouldShowCode")
    related_knowledge_points: list[str] = Field(
        default_factory=list, alias="relatedKnowledgePoints"
    )
    next_action: str = Field("", alias="nextAction")
    code_fragment: str | None = Field(default=None, alias="codeFragment")
    reference_code: str | None = Field(default=None, alias="referenceCode")
