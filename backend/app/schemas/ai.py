"""AI助教调用Schema — 调用成员一模块的请求/响应
对齐成员一 README (member5.md) 的接口定义：
- POST /api/ai/diagnose  — 问题诊断
- POST /api/ai/hint      — 分层提示
- POST /api/ai/chat      — 继续追问
- POST /api/ai/review    — 学习复盘

所有AI接口统一使用嵌套请求结构:
{ studentId, task, submission, evaluationResult, studentProfile, context }
"""
from typing import Optional, List
from pydantic import BaseModel


class AIStudentProfile(BaseModel):
    """学生画像 — 传给AI助教"""
    level: str = "beginner"
    currentHintLevel: int = 1
    previousErrorCount: int = 0


class AIDiagnoseRequest(BaseModel):
    """POST /api/ai/diagnose — 问题诊断"""
    studentId: str
    task: dict = {}
    submission: dict = {}
    evaluationResult: dict = {}
    studentProfile: AIStudentProfile = AIStudentProfile()
    context: dict = {}


class AIDiagnoseResponse(BaseModel):
    """AI助教诊断返回体"""
    diagnosis: str = ""
    errorType: str = ""
    knowledgePoints: List[str] = []
    hintLevel: int = 1
    hint: str = ""
    question: str = ""
    shouldShowCode: bool = False
    referenceCode: str = ""
    learningSuggestion: str = ""


class AIHintRequest(BaseModel):
    """POST /api/ai/hint — 分层提示"""
    studentId: str
    submissionId: str = ""
    task: dict = {}
    submission: dict = {}
    evaluationResult: dict = {}
    studentProfile: AIStudentProfile = AIStudentProfile()
    context: dict = {}
    requestedHintLevel: int = 2


class AIChatRequest(BaseModel):
    """POST /api/ai/chat — 继续追问（学生追问AI）"""
    studentId: str
    submissionId: str = ""
    query: str = ""
    task: dict = {}
    submission: dict = {}
    evaluationResult: dict = {}
    studentProfile: AIStudentProfile = AIStudentProfile()
    context: dict = {}
    conversationHistory: List[dict] = []


class AIChatResponse(BaseModel):
    """AI追问返回体"""
    response: str = ""
    hintLevel: int = 1
    shouldShowCode: bool = False
    referenceCode: str = ""
    knowledgePoints: List[str] = []


class AIReviewRequest(BaseModel):
    """POST /api/ai/review — 学习复盘"""
    studentId: str
    submissionId: str = ""
    task: dict = {}
    submission: dict = {}
    evaluationResult: dict = {}
    studentProfile: AIStudentProfile = AIStudentProfile()
    context: dict = {}
    previousAIRecords: List[dict] = []


class AIReviewResponse(BaseModel):
    """AI复盘返回体"""
    summary: str = ""
    errorAnalysis: List[dict] = []
    knowledgeGaps: List[str] = []
    codeSuggestions: str = ""
    learningPath: str = ""
