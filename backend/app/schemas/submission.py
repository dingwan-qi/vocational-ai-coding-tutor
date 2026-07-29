"""提交相关Schema"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, field_validator


class FileItem(BaseModel):
    """多文件项目的单个文件"""
    fileName: str
    content: str


class SubmissionCreate(BaseModel):
    """学生提交代码的请求体"""
    studentId: str  # 前端传学生业务ID
    learningTaskId: Optional[int] = None
    taskId: str  # 前端传任务业务ID
    taskType: str  # algorithm / database / frontend / backend / project
    language: str
    sourceCode: str = ""
    files: Optional[List[FileItem]] = None
    submitType: str = "run"  # run / submit
    submittedAt: Optional[str] = None

    @field_validator("studentId", "taskId", mode="before")
    @classmethod
    def stringify_ids(cls, value):
        if value is None:
            return value
        return str(value)


class SubmissionPublic(BaseModel):
    """提交记录返回体"""
    id: int
    submissionId: str
    studentId: int
    learningTaskId: int
    taskId: int
    taskType: str
    language: str
    sourceCode: str
    submitType: str
    status: str
    score: int
    passedCount: int
    totalCount: int
    executionTime: int
    memoryUsage: float
    errorLine: int
    errorMessage: str
    submittedAt: Optional[str] = None
    completedAt: Optional[str] = None

    # 关联数据（可选）
    evaluationResult: Optional[dict] = None
    aiRecords: Optional[List[dict]] = None
