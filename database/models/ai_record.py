"""AI助教记录模型 — 保存成员一AI助教模块的诊断和提示记录"""
from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field, Relationship


class AIRecord(SQLModel, table=True):
    __tablename__ = "ai_records"

    id: Optional[int] = Field(default=None, primary_key=True)
    submissionId: str = Field(max_length=50, foreign_key="submissions.submissionId", index=True)
    studentId: int = Field(index=True)
    recordType: str = Field(max_length=30)  # diagnose / hint / review / follow_up
    # AI输入
    taskSnapshot: str = Field(max_length=50000, default="")  # 题目快照JSON
    evaluationSnapshot: str = Field(max_length=50000, default="")  # 测评结果快照JSON
    studentLevel: str = Field(max_length=20, default="beginner")
    hintLevel: int = Field(default=1)
    # AI返回
    diagnosis: str = Field(max_length=5000, default="")
    errorType: str = Field(max_length=100, default="")
    knowledgePoints: str = Field(max_length=2000, default="")  # JSON数组
    hint: str = Field(max_length=5000, default="")
    question: str = Field(max_length=2000, default="")
    shouldShowCode: bool = Field(default=False)
    learningSuggestion: str = Field(max_length=3000, default="")
    referenceCode: str = Field(max_length=20000, default="")
    # 学生追问
    studentQuery: str = Field(max_length=5000, default="")
    aiResponse: str = Field(max_length=5000, default="")
    # 元数据
    rawResponse: str = Field(max_length=200000, default="")  # AI原始返回（调试用）
    createdAt: datetime = Field(default_factory=datetime.now)

    submission: "Submission" = Relationship(back_populates="aiRecords")
