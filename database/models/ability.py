"""能力画像与推荐结果模型 — 保存成员五推荐模块的返回数据"""
from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field


class AbilityProfile(SQLModel, table=True):
    __tablename__ = "ability_profiles"

    id: Optional[int] = Field(default=None, primary_key=True)
    studentId: int = Field(unique=True, index=True)
    overallLevel: str = Field(max_length=20, default="beginner")  # beginner / intermediate / advanced
    overallScore: int = Field(default=0)  # 0-100
    knowledgeMastery: str = Field(max_length=100000, default="")  # JSON，知识点掌握度详情
    abilityDimensions: str = Field(max_length=10000, default="")  # JSON, 各维度得分
    updatedAt: datetime = Field(default_factory=datetime.now)


class Recommendation(SQLModel, table=True):
    __tablename__ = "recommendations"

    id: Optional[int] = Field(default=None, primary_key=True)
    studentId: int = Field(index=True)
    taskId: int = Field(default=0)
    title: str = Field(max_length=300, default="")
    taskType: str = Field(max_length=30, default="")
    difficulty: str = Field(max_length=20, default="basic")
    knowledgePoints: str = Field(max_length=2000, default="")  # JSON
    reason: str = Field(max_length=1000, default="")
    priority: int = Field(default=0)
    batchId: str = Field(max_length=50, default="")  # 推荐批次ID
    createdAt: datetime = Field(default_factory=datetime.now)


class HintUsageLog(SQLModel, table=True):
    __tablename__ = "hint_usage_logs"

    id: Optional[int] = Field(default=None, primary_key=True)
    studentId: int = Field(index=True)
    submissionId: str = Field(max_length=50, index=True)
    aiRecordId: int = Field(default=0)
    hintLevel: int = Field(default=1)
    hintType: str = Field(max_length=50, default="")  # thinking_direction / knowledge_hint / error_location
    createdAt: datetime = Field(default_factory=datetime.now)
