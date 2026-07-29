"""测评结果模型 — 保存成员二综合测评模块的返回结果"""
from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field, Relationship, Column, JSON


class EvaluationResult(SQLModel, table=True):
    __tablename__ = "evaluation_results"

    id: Optional[int] = Field(default=None, primary_key=True)
    submissionId: str = Field(
        max_length=50, foreign_key="submissions.submissionId", unique=True, index=True
    )
    evaluationStatus: str = Field(max_length=30)  # ACCEPTED / WRONG_ANSWER / COMPILE_ERROR 等
    score: int = Field(default=0)
    passedCount: int = Field(default=0)
    totalCount: int = Field(default=0)
    executionTime: int = Field(default=0)  # ms
    memoryUsage: float = Field(default=0.0)  # MB
    errorLine: int = Field(default=0)
    errorMessage: str = Field(max_length=5000, default="")
    actualOutput: str = Field(max_length=10000, default="")
    expectedOutput: str = Field(max_length=10000, default="")
    possibleErrorType: str = Field(max_length=100, default="")
    relatedKnowledgePoints: str = Field(max_length=2000, default="")  # JSON数组
    testCaseResults: str = Field(max_length=50000, default="")  # JSON数组
    # 扩展结果（JSON字符串）
    extendedResults: str = Field(max_length=50000, default="")  # SQL扩展/前端checks/后端apiResults
    rawResult: str = Field(max_length=200000, default="")  # 完整的原始返回JSON（调试用）
    evaluatedAt: datetime = Field(default_factory=datetime.now)

    submission: "Submission" = Relationship(back_populates="evaluationResult")
