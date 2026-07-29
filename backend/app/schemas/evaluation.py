"""测评调用Schema — 调用成员二模块的请求/响应"""
from typing import Optional, List
from pydantic import BaseModel


class EvaluationRequest(BaseModel):
    """调用综合测评模块的请求体"""
    submissionId: str
    taskId: str
    taskType: str
    language: str
    sourceCode: str
    timeLimit: int = 2000
    memoryLimit: int = 128
    testCases: List[dict] = []


class EvaluationResponse(BaseModel):
    """综合测评模块的返回体 — 成员二定义的结构"""
    submissionId: str = ""
    evaluationStatus: str = "PENDING"
    score: int = 0
    passedCount: int = 0
    totalCount: int = 0
    executionTime: int = 0
    memoryUsage: float = 0.0
    errorLine: int = 0
    errorMessage: str = ""
    actualOutput: str = ""
    expectedOutput: str = ""
    possibleErrorType: str = ""
    relatedKnowledgePoints: List[str] = []
    testCaseResults: List[dict] = []
    # 扩展字段
    expectedColumns: Optional[List[str]] = None
    actualColumns: Optional[List[str]] = None
    expectedRowCount: Optional[int] = None
    actualRowCount: Optional[int] = None
    checks: Optional[List[dict]] = None  # 前端检查
    apiResults: Optional[List[dict]] = None  # 后端API检查
