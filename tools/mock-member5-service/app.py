from datetime import datetime
from typing import Any

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(
    title="mock-member5-service",
    description="演示用成员五Mock服务，仅用于能力画像、推荐和教师分析接口占位演示。",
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


@app.get("/api/health")
def health() -> dict[str, Any]:
    return response(
        {
            "service": "mock-member5-service",
            "status": "UP",
            "mock": True,
            "note": "成员五当前仓库内容主要为文档和Mock数据，本服务仅用于本地演示。",
        }
    )


@app.get("/api/profiles/{student_id}")
def get_profile(student_id: str) -> dict[str, Any]:
    return response(
        {
            "studentId": student_id,
            "overallLevel": "beginner",
            "weakKnowledgePoints": [
                {
                    "knowledgePointId": "loop_boundary",
                    "knowledgePointName": "循环边界",
                }
            ],
            "masteredKnowledgePoints": [],
        }
    )


@app.get("/api/recommendations/{student_id}")
def get_recommendations(student_id: str) -> dict[str, Any]:
    return response(
        {
            "studentId": student_id,
            "recommendations": [
                {
                    "taskId": "task_loop_002",
                    "title": "循环边界专项练习",
                    "difficulty": "basic",
                    "priority": 1,
                    "knowledgePoints": [
                        {
                            "knowledgePointId": "loop_boundary",
                            "knowledgePointName": "循环边界",
                        }
                    ],
                }
            ],
        }
    )


@app.get("/api/teacher/analysis")
def teacher_analysis(
    classId: str = Query(...),
    courseId: str | None = None,
    startTime: str | None = None,
    endTime: str | None = None,
) -> dict[str, Any]:
    return response(
        {
            "classId": classId,
            "courseId": courseId,
            "range": {"startTime": startTime, "endTime": endTime},
            "summary": "演示数据：班级在循环边界和SQL连接查询上需要加强。",
            "mock": True,
        }
    )
