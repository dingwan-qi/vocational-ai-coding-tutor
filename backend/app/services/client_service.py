"""外部服务HTTP客户端 — 调用成员一、二、五的模块"""
import json
import httpx
from typing import Optional
from app.config import settings
from app.schemas.evaluation import EvaluationRequest, EvaluationResponse
from app.schemas.ai import (
    AIDiagnoseRequest, AIDiagnoseResponse,
    AIHintRequest, AIReviewRequest, AIChatRequest,
)


class ServiceClient:
    """统一的HTTP客户端，调用其他成员的微服务"""

    def __init__(self):
        self.eval_url = settings.EVALUATION_SERVICE_URL
        self.ai_url = settings.AI_SERVICE_URL
        self.rec_url = settings.RECOMMENDATION_SERVICE_URL

    # ========== 成员二：综合智能测评模块 ==========

    async def call_evaluation(self, request: EvaluationRequest) -> dict:
        """POST /api/evaluations — 调用综合测评模块"""
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                payload = request.model_dump(by_alias=True)
                payload.setdefault("code", request.sourceCode)
                resp = await client.post(
                    f"{self.eval_url}/api/evaluations",
                    json=payload,
                )
                resp.raise_for_status()
                result = resp.json()
                # 成员二按统一格式{code, message, data}返回
                return self._normalize_evaluation_result(result.get("data", result))
            except httpx.HTTPError as e:
                return {
                    "evaluationStatus": "SYSTEM_ERROR",
                    "errorMessage": f"测评服务调用失败: {str(e)}",
                    "score": 0,
                    "passedCount": 0,
                    "totalCount": 0,
                }

    def _normalize_evaluation_result(self, result: dict) -> dict:
        """兼容成员二当前返回结构和业务后端统一测评结构。"""
        if "evaluationStatus" in result:
            return result

        success = bool(result.get("success"))
        status = "ACCEPTED" if success else "WRONG_ANSWER"
        possible_error_type = result.get("possibleErrorType") or result.get("errorType") or ""
        return {
            "evaluationStatus": status,
            "score": 100 if success else 0,
            "passedCount": 1 if success else 0,
            "totalCount": 1,
            "executionTime": result.get("executionTime", 0),
            "memoryUsage": result.get("memoryUsage", 0.0),
            "errorLine": result.get("errorLine") or result.get("line") or 0,
            "errorMessage": result.get("errorMessage") or result.get("message") or "",
            "actualOutput": result.get("actualOutput", ""),
            "expectedOutput": result.get("expectedOutput", ""),
            "possibleErrorType": possible_error_type,
            "relatedKnowledgePoints": result.get("relatedKnowledgePoints", []),
            "testCaseResults": result.get("testCaseResults", []),
        }

    async def get_evaluation(self, eval_id: str) -> dict:
        """GET /api/evaluations/{id} — 获取测评详情"""
        async with httpx.AsyncClient(timeout=10.0) as client:
            try:
                resp = await client.get(f"{self.eval_url}/api/evaluations/{eval_id}")
                resp.raise_for_status()
                result = resp.json()
                data = result.get("data", result)
                if "relatedKnowledgePoints" in data and "knowledgePoints" not in data:
                    data["knowledgePoints"] = data["relatedKnowledgePoints"]
                return data
            except httpx.HTTPError:
                return {}

    # ========== 成员一：个性化AI助教模块 ==========

    async def call_ai_diagnose(self, request: AIDiagnoseRequest) -> dict:
        """POST /api/ai/diagnose — 调用AI诊断"""
        async with httpx.AsyncClient(timeout=60.0) as client:
            try:
                resp = await client.post(
                    f"{self.ai_url}/api/ai/diagnose",
                    json=request.model_dump(by_alias=True),
                )
                resp.raise_for_status()
                result = resp.json()
                data = result.get("data", result)
                if "answer" in data and "response" not in data:
                    data["response"] = data["answer"]
                if "relatedKnowledgePoints" in data and "knowledgePoints" not in data:
                    data["knowledgePoints"] = data["relatedKnowledgePoints"]
                return data
            except httpx.HTTPError as e:
                return {
                    "diagnosis": f"AI服务暂不可用: {str(e)}",
                    "errorType": "",
                    "knowledgePoints": [],
                    "hintLevel": 1,
                    "hint": "AI助教服务暂时不可用，请稍后再试。",
                    "question": "",
                    "shouldShowCode": False,
                    "referenceCode": "",
                    "learningSuggestion": "",
                }

    async def call_ai_hint(self, request: AIHintRequest) -> dict:
        """POST /api/ai/hint — 请求下一级提示"""
        async with httpx.AsyncClient(timeout=60.0) as client:
            try:
                resp = await client.post(
                    f"{self.ai_url}/api/ai/hint",
                    json=request.model_dump(by_alias=True),
                )
                resp.raise_for_status()
                result = resp.json()
                data = result.get("data", result)
                if "answer" in data and "response" not in data:
                    data["response"] = data["answer"]
                return data
            except httpx.HTTPError as e:
                return {
                    "hintLevel": request.requestedHintLevel,
                    "hint": f"AI助教服务暂时不可用: {str(e)}",
                    "question": "",
                    "shouldShowCode": False,
                }

    async def call_ai_chat(self, request: AIChatRequest) -> dict:
        """POST /api/ai/chat — 学生继续追问"""
        async with httpx.AsyncClient(timeout=60.0) as client:
            try:
                resp = await client.post(
                    f"{self.ai_url}/api/ai/chat",
                    json=request.model_dump(by_alias=True),
                )
                resp.raise_for_status()
                result = resp.json()
                data = result.get("data", result)
                if "answer" in data and "response" not in data:
                    data["response"] = data["answer"]
                return data
            except httpx.HTTPError as e:
                return {
                    "response": f"AI助教服务暂时不可用: {str(e)}",
                    "hintLevel": 1,
                    "shouldShowCode": False,
                    "referenceCode": "",
                    "knowledgePoints": [],
                }

    async def call_ai_review(self, request: AIReviewRequest) -> dict:
        """POST /api/ai/review — 请求学习复盘"""
        async with httpx.AsyncClient(timeout=60.0) as client:
            try:
                resp = await client.post(
                    f"{self.ai_url}/api/ai/review",
                    json=request.model_dump(by_alias=True),
                )
                resp.raise_for_status()
                result = resp.json()
                return result.get("data", result)
            except httpx.HTTPError as e:
                return {
                    "summary": f"复盘服务暂不可用: {str(e)}",
                    "errorAnalysis": [],
                    "codeSuggestions": [],
                }

    # ========== 成员五：个性化推荐模块 ==========

    async def get_profile(self, student_id: str) -> dict:
        """GET /api/profiles/{studentId} — 获取能力画像（代理）"""
        async with httpx.AsyncClient(timeout=10.0) as client:
            try:
                resp = await client.get(f"{self.rec_url}/api/profiles/{student_id}")
                resp.raise_for_status()
                result = resp.json()
                return result.get("data", result)
            except httpx.HTTPError:
                return {}

    async def get_recommendations(self, student_id: str) -> dict:
        """GET /api/recommendations/{studentId} — 获取推荐（代理）"""
        async with httpx.AsyncClient(timeout=10.0) as client:
            try:
                resp = await client.get(
                    f"{self.rec_url}/api/recommendations/{student_id}"
                )
                resp.raise_for_status()
                result = resp.json()
                return result.get("data", result)
            except httpx.HTTPError:
                return {"recommendations": []}

    async def get_teacher_analysis(self, params: dict) -> dict:
        """GET /api/teacher/analysis — 获取教师端分析（代理）"""
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                resp = await client.get(
                    f"{self.rec_url}/api/teacher/analysis", params=params
                )
                resp.raise_for_status()
                result = resp.json()
                return result.get("data", result)
            except httpx.HTTPError:
                return {}


# 全局单例
service_client = ServiceClient()
