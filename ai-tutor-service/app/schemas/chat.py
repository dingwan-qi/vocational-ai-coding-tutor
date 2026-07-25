from pydantic import BaseModel, ConfigDict, Field


class ChatData(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    answer: str
    hint_level: int = Field(..., alias="hintLevel")
    contains_code: bool = Field(False, alias="containsCode")
    should_show_code: bool = Field(False, alias="shouldShowCode")
    next_action: str = Field("", alias="nextAction")
