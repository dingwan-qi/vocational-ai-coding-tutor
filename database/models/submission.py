"""提交记录模型"""
from datetime import datetime
from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship


class SubmissionBase(SQLModel):
    studentId: int = Field(foreign_key="users.id", index=True)
    learningTaskId: int = Field(foreign_key="learning_tasks.id", index=True)
    taskId: int = Field(index=True)
    taskType: str = Field(max_length=30)  # algorithm / database / frontend / backend / project
    language: str = Field(max_length=30)
    sourceCode: str = Field(max_length=100000, default="")
    files: str = Field(max_length=200000, default="")  # JSON字符串，多文件项目
    submitType: str = Field(max_length=20)  # run / submit
    status: str = Field(max_length=30, default="PENDING")  # PENDING → RUNNING → ACCEPTED / ...
    score: int = Field(default=0)
    passedCount: int = Field(default=0)
    totalCount: int = Field(default=0)
    executionTime: int = Field(default=0)  # ms
    memoryUsage: float = Field(default=0.0)  # MB
    errorLine: int = Field(default=0)
    errorMessage: str = Field(max_length=5000, default="")


class Submission(SubmissionBase, table=True):
    __tablename__ = "submissions"

    id: Optional[int] = Field(default=None, primary_key=True)
    submissionId: str = Field(max_length=50, unique=True, index=True)  # 业务ID: sub_xxx
    submittedAt: datetime = Field(default_factory=datetime.now)
    completedAt: Optional[datetime] = Field(default=None)

    student: "User" = Relationship(back_populates="submissions")
    learningTask: "LearningTask" = Relationship(back_populates="submissions")
    evaluationResult: Optional["EvaluationResult"] = Relationship(back_populates="submission")
    aiRecords: List["AIRecord"] = Relationship(back_populates="submission")
