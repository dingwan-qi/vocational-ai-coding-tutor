from datetime import datetime
import os
import subprocess
import sys
import tempfile
from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(
    title="mock-evaluation-service",
    description="Local mock evaluation service for integrated demo.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def response(data: Any) -> dict[str, Any]:
    return {
        "code": 200,
        "message": "success",
        "data": data,
        "timestamp": datetime.now().replace(microsecond=0).isoformat(),
    }


@app.get("/api/evaluations/health")
def health() -> dict[str, Any]:
    return response(
        {
            "service": "mock-evaluation-service",
            "status": "UP",
            "mock": True,
            "note": "Local demo mock. Python submissions are executed against task test cases.",
        }
    )


@app.post("/api/evaluations")
def evaluate(payload: dict[str, Any]) -> dict[str, Any]:
    source_code = payload.get("sourceCode") or payload.get("code") or ""
    language = (payload.get("language") or "python").lower()
    test_cases = payload.get("testCases") or [
        {"input": "10", "expectedOutput": "55", "score": 50, "isHidden": False},
        {"input": "100", "expectedOutput": "5050", "score": 50, "isHidden": False},
    ]

    if language == "python":
        return response(_run_python(source_code, test_cases))

    return response(_simple_pattern_result(source_code, test_cases))


def _run_python(source_code: str, test_cases: list[dict[str, Any]]) -> dict[str, Any]:
    script_path = ""
    try:
        with tempfile.NamedTemporaryFile("w", suffix=".py", encoding="utf-8", delete=False) as file:
            file.write(source_code)
            script_path = file.name

        test_results = []
        passed_count = 0
        earned_score = 0
        first_error = ""
        first_error_line = 0
        possible_error_type = ""

        for index, test_case in enumerate(test_cases):
            result = _run_one_python_case(script_path, source_code, test_case, index)
            test_results.append(result)

            if result["status"] == "PASSED":
                passed_count += 1
                earned_score += int(result.get("score") or 0)
                continue

            if not first_error:
                first_error = result.get("errorMessage") or "输出结果不符合预期。"
                possible_error_type = result.get("possibleErrorType") or "WRONG_ANSWER"
                first_error_line = _guess_error_line(source_code, possible_error_type)

        total_count = len(test_results)
        evaluation_status = (
            "ACCEPTED" if total_count and passed_count == total_count else "WRONG_ANSWER"
        )
        if possible_error_type in {"COMPILE_ERROR", "RUNTIME_ERROR", "TIME_LIMIT_EXCEEDED"}:
            evaluation_status = possible_error_type

        return {
            "evaluationStatus": evaluation_status,
            "score": earned_score,
            "passedCount": passed_count,
            "totalCount": total_count,
            "executionTime": 35,
            "memoryUsage": 12,
            "errorLine": 0 if evaluation_status == "ACCEPTED" else first_error_line,
            "errorMessage": "" if evaluation_status == "ACCEPTED" else first_error,
            "actualOutput": test_results[-1]["actualOutput"] if test_results else "",
            "expectedOutput": test_results[-1]["expectedOutput"] if test_results else "",
            "possibleErrorType": "" if evaluation_status == "ACCEPTED" else possible_error_type,
            "relatedKnowledgePoints": _sum_knowledge_points(),
            "testCaseResults": test_results,
        }
    finally:
        if script_path:
            try:
                os.remove(script_path)
            except OSError:
                pass


def _run_one_python_case(
    script_path: str,
    source_code: str,
    test_case: dict[str, Any],
    index: int,
) -> dict[str, Any]:
    input_text = str(test_case.get("input", ""))
    expected = str(test_case.get("expectedOutput", "")).strip()
    score = int(test_case.get("score", 0) or 0)

    try:
        completed = subprocess.run(
            [sys.executable, script_path],
            input=input_text,
            text=True,
            capture_output=True,
            timeout=3,
        )
    except subprocess.TimeoutExpired:
        return _case_result(
            index,
            test_case,
            actual="",
            status="TIME_LIMIT_EXCEEDED",
            error_message="程序运行超时。",
            possible_error_type="TIME_LIMIT_EXCEEDED",
        )

    actual = completed.stdout.strip()
    if completed.returncode != 0:
        stderr = (completed.stderr or "程序运行出错。").strip()
        error_type = "COMPILE_ERROR" if _is_compile_error(stderr) else "RUNTIME_ERROR"
        return _case_result(
            index,
            test_case,
            actual=actual,
            status=error_type,
            error_message=stderr,
            possible_error_type=error_type,
        )

    if actual == expected:
        return _case_result(
            index,
            test_case,
            actual=actual,
            status="PASSED",
            error_message="",
            possible_error_type="",
        )

    return _case_result(
        index,
        test_case,
        actual=actual,
        status="FAILED",
        error_message="输出结果不符合预期。",
        possible_error_type=_guess_wrong_answer_type(source_code),
    )


def _case_result(
    index: int,
    test_case: dict[str, Any],
    actual: str,
    status: str,
    error_message: str,
    possible_error_type: str,
) -> dict[str, Any]:
    passed = status == "PASSED"
    return {
        "caseId": test_case.get("caseId") or test_case.get("testCaseId") or f"case_{index + 1:03d}",
        "status": status,
        "input": str(test_case.get("input", "")),
        "expectedOutput": str(test_case.get("expectedOutput", "")).strip(),
        "actualOutput": actual,
        "score": int(test_case.get("score", 0) or 0),
        "isHidden": bool(test_case.get("isHidden", False)),
        "passed": passed,
        "errorMessage": error_message,
        "possibleErrorType": possible_error_type,
    }


def _simple_pattern_result(source_code: str, test_cases: list[dict[str, Any]]) -> dict[str, Any]:
    compact = source_code.replace(" ", "")
    fixed = "range(1,n+1)" in compact
    total_score = sum(int(tc.get("score", 0) or 0) for tc in test_cases) or 100
    test_results = [
        {
            "caseId": tc.get("caseId") or f"case_{index + 1:03d}",
            "status": "PASSED" if fixed else "FAILED",
            "input": str(tc.get("input", "")),
            "expectedOutput": str(tc.get("expectedOutput", "")),
            "actualOutput": str(tc.get("expectedOutput", "")) if fixed else "",
            "score": int(tc.get("score", 0) or 0),
            "isHidden": bool(tc.get("isHidden", False)),
            "passed": fixed,
        }
        for index, tc in enumerate(test_cases)
    ]
    return {
        "evaluationStatus": "ACCEPTED" if fixed else "WRONG_ANSWER",
        "score": total_score if fixed else 0,
        "passedCount": len(test_cases) if fixed else 0,
        "totalCount": len(test_cases),
        "executionTime": 35,
        "memoryUsage": 12,
        "errorLine": 0 if fixed else 3,
        "errorMessage": "" if fixed else "输出结果不符合预期。",
        "actualOutput": test_results[-1]["actualOutput"] if test_results else "",
        "expectedOutput": test_results[-1]["expectedOutput"] if test_results else "",
        "possibleErrorType": "" if fixed else "WRONG_ANSWER",
        "relatedKnowledgePoints": _sum_knowledge_points(),
        "testCaseResults": test_results,
    }


def _is_compile_error(stderr: str) -> bool:
    return "SyntaxError" in stderr or "IndentationError" in stderr


def _guess_wrong_answer_type(source_code: str) -> str:
    if "range(1,n)" in source_code.replace(" ", ""):
        return "LOOP_BOUNDARY_ERROR"
    return "WRONG_ANSWER"


def _guess_error_line(source_code: str, error_type: str) -> int:
    if error_type == "LOOP_BOUNDARY_ERROR":
        for index, line in enumerate(source_code.splitlines(), start=1):
            if "range(1,n)" in line.replace(" ", ""):
                return index
    return 0


def _sum_knowledge_points() -> list[dict[str, str]]:
    return [
        {
            "knowledgePointId": "loop_boundary",
            "knowledgePointName": "循环边界",
        },
        {
            "knowledgePointId": "python_range",
            "knowledgePointName": "range函数",
        },
    ]
