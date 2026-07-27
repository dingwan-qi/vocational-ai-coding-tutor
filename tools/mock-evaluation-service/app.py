from datetime import datetime
from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(
    title="mock-evaluation-service",
    description="演示用Mock测评服务，不代表正式综合测评模块。",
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
            "note": "当前录制使用Mock测评结果，仅用于演示AI助教与前端、后端之间的数据流程。",
        }
    )


@app.post("/api/evaluations")
def evaluate(payload: dict[str, Any]) -> dict[str, Any]:
    source_code = payload.get("sourceCode") or payload.get("code") or ""
    fixed = "range(1, n + 1)" in source_code or "range(1,n+1)" in source_code.replace(" ", "")
    data = {
        "evaluationStatus": "ACCEPTED" if fixed else "WRONG_ANSWER",
        "score": 100 if fixed else 50,
        "passedCount": 2 if fixed else 1,
        "totalCount": 2,
        "executionTime": 35,
        "memoryUsage": 12,
        "errorLine": 0 if fixed else 3,
        "errorMessage": "" if fixed else "循环结束边界未包含n，导致少算最后一个数。",
        "actualOutput": "55" if fixed else "45",
        "expectedOutput": "55",
        "possibleErrorType": "" if fixed else "LOOP_BOUNDARY_ERROR",
        "relatedKnowledgePoints": [
            {
                "knowledgePointId": "loop_boundary",
                "knowledgePointName": "循环边界",
            },
            {
                "knowledgePointId": "python_range",
                "knowledgePointName": "range函数",
            },
        ],
        "testCaseResults": [
            {
                "caseId": "case_001",
                "status": "PASSED",
                "input": "5",
                "expectedOutput": "15",
                "actualOutput": "15",
                "score": 50,
                "isHidden": False,
            },
            {
                "caseId": "case_002",
                "status": "PASSED" if fixed else "FAILED",
                "input": "10",
                "expectedOutput": "55",
                "actualOutput": "55" if fixed else "45",
                "score": 50,
                "isHidden": False,
            },
        ],
    }
    return response(data)
