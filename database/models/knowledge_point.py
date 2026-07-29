"""知识点模型"""
from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field


class KnowledgePoint(SQLModel, table=True):
    __tablename__ = "knowledge_points"

    id: Optional[int] = Field(default=None, primary_key=True)
    knowledgePointId: str = Field(max_length=100, unique=True, index=True)  # 如 common.problem.understanding
    knowledgePointName: str = Field(max_length=200)
    domain: str = Field(max_length=50, index=True)  # common / python / java / sql / backend / frontend
    module: str = Field(max_length=50)  # problemSolving / basic / io / control / loop 等
    learningStage: str = Field(max_length=30)  # foundation / application / advanced / comprehensive
    description: str = Field(max_length=2000, default="")
    prerequisites: str = Field(max_length=2000, default="")  # JSON字符串，前置知识点ID列表
    learningObjectives: str = Field(max_length=2000, default="")  # JSON字符串
    commonErrors: str = Field(max_length=2000, default="")  # JSON字符串
    relatedErrorTypes: str = Field(max_length=1000, default="")  # JSON字符串
    taskTypes: str = Field(max_length=500, default="")  # JSON字符串
    languages: str = Field(max_length=500, default="")  # JSON字符串
    phase: str = Field(max_length=20, default="phase1")
    enabled: bool = Field(default=True)
    displayOrder: int = Field(default=0)
    createdAt: datetime = Field(default_factory=datetime.now)
    updatedAt: datetime = Field(default_factory=datetime.now)
