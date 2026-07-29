from __future__ import annotations

from copy import deepcopy
from uuid import uuid4

from app.agents.base import BaseAgent
from app.agents.models import AgentState
from app.schemas.evaluation import EvaluationRequest
from app.services.client_service import service_client


class CodeEvaluationAgent(BaseAgent):
    name = "CodeEvaluationAgent"
    action = "run_code_and_verify_test_cases"
    max_retries = 1

    async def _run(self, state: AgentState) -> AgentState:
        tool_trace: list[dict] = []
        code = state.submission.get("sourceCode") or state.submission.get("code") or ""
        task = state.task or {}

        add_stage(
            tool_trace,
            "VALIDATE_REQUEST",
            "SUCCESS" if code.strip() else "SKIPPED",
            {
                "hasCode": bool(code.strip()),
                "testCaseCount": len(task.get("testCases") or []),
            },
        )
        if not code.strip():
            state.evaluationResult = {
                "evaluationStatus": "SKIPPED",
                "errorMessage": "没有提交代码，代码评测Agent跳过。",
                "score": 0,
                "testCaseResults": [],
                "evaluationAgentTrace": tool_trace,
            }
            return state

        language = task.get("language") or infer_language(code)
        task_type = task.get("taskType") or infer_task_type(task, code)
        add_stage(
            tool_trace,
            "SELECT_EVALUATOR",
            "SUCCESS",
            {
                "language": language,
                "taskType": task_type,
                "toolService": "member2-code-evaluation",
                "endpoint": "/api/evaluations",
            },
        )

        request = EvaluationRequest(
            submissionId=state.submission.get("submissionId") or f"agent_{uuid4().hex[:10]}",
            taskId=str(task.get("taskId") or task.get("id") or "agent_demo_task"),
            taskType=task_type,
            language=language,
            sourceCode=code,
            timeLimit=int(task.get("timeLimit") or 2000),
            memoryLimit=int(task.get("memoryLimit") or 128),
            testCases=task.get("testCases") or demo_grade_test_cases(),
        )

        add_stage(
            tool_trace,
            "RUN_EVALUATION",
            "STARTED",
            {"caseCount": len(request.testCases), "source": "member2 evaluation-service"},
        )
        result = await service_client.call_evaluation(request)
        add_stage(
            tool_trace,
            "RUN_EVALUATION",
            "SUCCESS",
            {
                "evaluationStatus": result.get("evaluationStatus"),
                "score": result.get("score"),
                "passedCount": result.get("passedCount") or result.get("passedTestCases"),
                "totalCount": result.get("totalCount") or result.get("totalTestCases"),
            },
        )
        add_stage(
            tool_trace,
            "CLASSIFY_ERROR",
            "SUCCESS",
            {"possibleErrorType": result.get("possibleErrorType") or result.get("errorType") or ""},
        )

        result["securityPolicy"] = {
            "timeoutMs": request.timeLimit,
            "memoryLimitMb": request.memoryLimit,
            "tempDirectory": True,
            "cleanupAfterRun": True,
            "networkBlockedInProduction": "正式部署应使用 Docker sandbox 或受限 runner。",
            "outputComparedWithTests": True,
        }
        result["evaluationAgentTrace"] = tool_trace
        state.evaluationResult = result

        candidate = build_candidate_fix(code, request.language)
        generated = bool(candidate and candidate != code)
        add_stage(
            tool_trace,
            "GENERATE_CANDIDATE_FIX",
            "SUCCESS" if generated else "SKIPPED",
            {
                "generated": generated,
                "generator": "deterministic_rule",
                "llmUsed": False,
                "note": "当前CodeEvaluationAgent未直接调用大模型；候选修复为内部规则生成。",
            },
        )

        if generated:
            verify_request = request.model_copy(update={"sourceCode": candidate})
            add_stage(
                tool_trace,
                "VERIFY_CANDIDATE_FIX",
                "STARTED",
                {"exposeToStudent": False},
            )
            verify_result = await service_client.call_evaluation(verify_request)
            add_stage(
                tool_trace,
                "VERIFY_CANDIDATE_FIX",
                "SUCCESS",
                {
                    "verificationStatus": verify_result.get("evaluationStatus"),
                    "verificationScore": verify_result.get("score"),
                },
            )
            state.internalVerification = {
                "candidateFixGenerated": True,
                "candidateFixReturnedToStudent": False,
                "verifiedStatus": verify_result.get("evaluationStatus"),
                "verifiedScore": verify_result.get("score"),
                "verifiedPassedCount": verify_result.get("passedCount") or verify_result.get("passedTestCases"),
                "verifiedTotalCount": verify_result.get("totalCount") or verify_result.get("totalTestCases"),
                "changedConcepts": infer_changed_concepts(code, candidate),
                "generator": "deterministic_rule",
                "llmUsed": False,
            }
        else:
            state.internalVerification = {
                "candidateFixGenerated": False,
                "candidateFixReturnedToStudent": False,
                "generator": "none",
                "llmUsed": False,
            }

        add_stage(
            tool_trace,
            "NORMALIZE_RESULT",
            "SUCCESS",
            {
                "nextAction": "RETRIEVE_KNOWLEDGE",
                "candidateFixReturnedToStudent": False,
            },
        )
        return state

    def output_summary(self, state: AgentState) -> str:
        result = state.evaluationResult
        return f"status={result.get('evaluationStatus')}, score={result.get('score')}"


def infer_language(code: str) -> str:
    lower = code.lower()
    if "select " in lower and " from " in lower:
        return "sql"
    if "public class" in code or "system.out" in lower:
        return "java"
    return "python"


def infer_task_type(task: dict, code: str) -> str:
    language = task.get("language") or infer_language(code)
    if language == "sql":
        return "database"
    return task.get("taskType") or "algorithm"


def add_stage(trace: list[dict], stage: str, status: str, data: dict | None = None) -> None:
    trace.append({"stage": stage, "status": status, "data": data or {}})


def demo_grade_test_cases() -> list[dict]:
    return [
        {
            "caseId": "public_normal",
            "input": "5\n59 60 85 86 100\n",
            "expectedOutput": "78.00\n100\n4\n3\n100 86 85 60 59",
            "score": 20,
            "isHidden": False,
        },
        {
            "caseId": "single_student",
            "input": "1\n60\n",
            "expectedOutput": "60.00\n60\n1\n0\n60",
            "score": 15,
            "isHidden": False,
        },
        {
            "caseId": "boundary_60",
            "input": "3\n59 60 61\n",
            "expectedOutput": "60.00\n61\n2\n0\n61 60 59",
            "score": 15,
            "isHidden": False,
        },
        {
            "caseId": "boundary_85",
            "input": "3\n84 85 86\n",
            "expectedOutput": "85.00\n86\n3\n2\n86 85 84",
            "score": 15,
            "isHidden": False,
        },
        {
            "caseId": "all_full",
            "input": "4\n100 100 100 100\n",
            "expectedOutput": "100.00\n100\n4\n4\n100 100 100 100",
            "score": 15,
            "isHidden": False,
        },
        {
            "caseId": "hidden_mixed",
            "input": "6\n0 60 75 85 99 100\n",
            "expectedOutput": "69.83\n100\n5\n3\n100 99 85 75 60 0",
            "score": 20,
            "isHidden": True,
        },
    ]


def build_candidate_fix(code: str, language: str) -> str:
    if language != "python":
        return ""
    fixed = deepcopy(code)
    fixed = fixed.replace("if score > 60:", "if score >= 60:")
    fixed = fixed.replace("if score > 85:", "if score >= 85:")
    fixed = fixed.replace("if score > 85\n", "if score >= 85:\n")
    fixed = fixed.replace("average = total / (n - 1)", "average = total / n")
    fixed = fixed.replace("sorted_scores = scores.sort(reverse=True)", "sorted_scores = sorted(scores, reverse=True)")
    return fixed


def infer_changed_concepts(original: str, fixed: str) -> list[str]:
    concepts: list[str] = []
    if "> 60" in original and ">= 60" in fixed:
        concepts.append("60分及格边界应包含等于")
    if "> 85" in original and ">= 85" in fixed:
        concepts.append("85分优秀边界应包含等于")
    if "n - 1" in original and "/ n" in fixed:
        concepts.append("平均值除数应使用学生人数n")
    if ".sort(" in original and "sorted(" in fixed:
        concepts.append("list.sort返回None，应使用sorted或先排序再输出")
    if "if score > 85\n" in original:
        concepts.append("if语句末尾缺少冒号")
    return concepts
