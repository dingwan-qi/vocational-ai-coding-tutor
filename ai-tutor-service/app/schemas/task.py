from pydantic import BaseModel, ConfigDict, Field

from app.schemas.enums import ProgrammingLanguage, TaskType


class Task(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    task_id: str = Field(..., alias="taskId")
    title: str
    task_type: TaskType = Field(..., alias="taskType")
    language: ProgrammingLanguage
    difficulty: str = "basic"
    description: str
    knowledge_points: list[str] = Field(default_factory=list, alias="knowledgePoints")
