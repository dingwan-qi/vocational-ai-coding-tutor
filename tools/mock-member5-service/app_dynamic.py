import json
import re
import sqlite3
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware


ROOT_DIR = Path(__file__).resolve().parents[2]
DB_PATH = ROOT_DIR / "demo.db"

app = FastAPI(
    title="member5-profile-recommendation-service",
    description="Ability profile, recommendation, teacher analysis service for local integrated demo.",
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


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def student_number(student_id: str) -> int:
    if str(student_id).isdigit():
        return int(student_id)
    match = re.search(r"(\d+)$", str(student_id))
    return int(match.group(1)) if match else 1


def parse_json_list(raw: Any) -> list[Any]:
    if isinstance(raw, list):
        return raw
    if not raw:
        return []
    try:
        parsed = json.loads(raw)
        return parsed if isinstance(parsed, list) else []
    except Exception:
        return []


def normalize_kps(raw: Any) -> list[dict[str, str]]:
    result: list[dict[str, str]] = []
    for item in parse_json_list(raw):
        if isinstance(item, dict):
            kp_id = str(item.get("knowledgePointId") or item.get("id") or item.get("name") or "")
            kp_name = str(item.get("knowledgePointName") or item.get("name") or kp_id)
        else:
            kp_id = str(item)
            kp_name = kp_id
        if kp_id:
            result.append({"knowledgePointId": kp_id, "knowledgePointName": kp_name})
    return result


def submissions_for_student(conn: sqlite3.Connection, sid: int) -> list[sqlite3.Row]:
    return conn.execute(
        """
        SELECT s.*, e.evaluationStatus, e.possibleErrorType, e.relatedKnowledgePoints, t.title, t.difficulty,
               t.knowledgePoints
        FROM submissions s
        LEFT JOIN evaluation_results e ON e.submissionId = s.submissionId
        LEFT JOIN tasks t ON t.id = s.taskId
        WHERE s.studentId = ?
        ORDER BY s.submittedAt DESC
        """,
        (sid,),
    ).fetchall()


def build_profile(student_id: str) -> dict[str, Any]:
    sid = student_number(student_id)
    with connect() as conn:
        rows = submissions_for_student(conn, sid)
        hint_count = conn.execute(
            "SELECT COUNT(*) FROM hint_usage_logs WHERE studentId = ?", (sid,)
        ).fetchone()[0]

    if not rows:
        return {
            "studentId": student_id,
            "overallLevel": "beginner",
            "overallScore": 0,
            "weakKnowledgePoints": [],
            "masteredKnowledgePoints": [],
            "abilityDimensions": {
                "correctRate": 0,
                "averageScore": 0,
                "hintCount": 0,
                "submissionCount": 0,
            },
            "dataSource": "sqlite",
        }

    total_score = sum(int(row["score"] or 0) for row in rows)
    avg_score = round(total_score / len(rows))
    accepted = sum(1 for row in rows if row["evaluationStatus"] == "ACCEPTED" or row["status"] == "ACCEPTED")
    correct_rate = round(accepted / len(rows), 2)
    overall_level = "advanced" if avg_score >= 85 else ("intermediate" if avg_score >= 60 else "beginner")

    kp_stats: dict[str, dict[str, Any]] = defaultdict(lambda: {"name": "", "scores": [], "errors": 0})
    for row in rows:
        kps = normalize_kps(row["relatedKnowledgePoints"]) or normalize_kps(row["knowledgePoints"])
        if not kps and row["possibleErrorType"]:
            kps = [{"knowledgePointId": row["possibleErrorType"], "knowledgePointName": row["possibleErrorType"]}]
        for kp in kps:
            stat = kp_stats[kp["knowledgePointId"]]
            stat["name"] = kp["knowledgePointName"]
            stat["scores"].append(int(row["score"] or 0))
            if row["evaluationStatus"] != "ACCEPTED":
                stat["errors"] += 1

    weak = []
    mastered = []
    for kp_id, stat in kp_stats.items():
        mastery = round(sum(stat["scores"]) / max(len(stat["scores"]), 1))
        item = {
            "knowledgePointId": kp_id,
            "knowledgePointName": stat["name"] or kp_id,
            "mastery": mastery,
            "errorCount": stat["errors"],
        }
        if mastery < 70 or stat["errors"] > 0:
            weak.append(item)
        elif mastery >= 85:
            mastered.append(item)

    weak.sort(key=lambda item: (item["mastery"], -item["errorCount"]))
    mastered.sort(key=lambda item: -item["mastery"])
    return {
        "studentId": student_id,
        "overallLevel": overall_level,
        "overallScore": avg_score,
        "weakKnowledgePoints": weak[:5],
        "masteredKnowledgePoints": mastered[:5],
        "abilityDimensions": {
            "correctRate": correct_rate,
            "averageScore": avg_score,
            "hintCount": hint_count,
            "submissionCount": len(rows),
        },
        "dataSource": "sqlite",
    }


def recommend_tasks(student_id: str) -> list[dict[str, Any]]:
    sid = student_number(student_id)
    profile = build_profile(student_id)
    weak_ids = [item["knowledgePointId"] for item in profile["weakKnowledgePoints"]]
    with connect() as conn:
        solved = {
            row["taskId"]
            for row in conn.execute(
                "SELECT taskId FROM submissions WHERE studentId = ? AND status = 'ACCEPTED'", (sid,)
            ).fetchall()
        }
        tasks = conn.execute(
            "SELECT id, title, taskType, difficulty, knowledgePoints FROM tasks WHERE isPublished = 1 ORDER BY id"
        ).fetchall()

    ranked: list[dict[str, Any]] = []
    for task in tasks:
        kps = normalize_kps(task["knowledgePoints"])
        kp_ids = {kp["knowledgePointId"] for kp in kps}
        match_count = len(kp_ids.intersection(weak_ids))
        if task["id"] in solved and match_count == 0:
            continue
        rank = 0 if match_count else 1
        ranked.append(
            {
                "taskId": str(task["id"]),
                "title": task["title"],
                "taskType": task["taskType"],
                "difficulty": task["difficulty"],
                "priority": rank,
                "knowledgePoints": kps,
                "reason": "针对薄弱知识点练习" if match_count else "巩固当前课程任务",
            }
        )
    ranked.sort(key=lambda item: (item["priority"], item["difficulty"], item["taskId"]))
    for index, item in enumerate(ranked[:6], start=1):
        item["priority"] = index
    return ranked[:6]


@app.get("/api/health")
def health() -> dict[str, Any]:
    return response(
        {
            "service": "member5-profile-recommendation-service",
            "status": "UP",
            "mock": False,
            "database": str(DB_PATH),
        }
    )


@app.get("/api/profiles/{student_id}")
def get_profile(student_id: str) -> dict[str, Any]:
    return response(build_profile(student_id))


@app.get("/api/recommendations/{student_id}")
def get_recommendations(student_id: str) -> dict[str, Any]:
    return response({"studentId": student_id, "recommendations": recommend_tasks(student_id)})


@app.get("/api/teacher/analysis")
def teacher_analysis(
    classId: str = Query(...),
    courseId: str | None = None,
    startTime: str | None = None,
    endTime: str | None = None,
) -> dict[str, Any]:
    with connect() as conn:
        total = conn.execute("SELECT COUNT(*) FROM submissions").fetchone()[0]
        avg_score = conn.execute("SELECT COALESCE(AVG(score), 0) FROM submissions").fetchone()[0]
        errors = conn.execute(
            """
            SELECT possibleErrorType, COUNT(*) AS count
            FROM evaluation_results
            WHERE possibleErrorType IS NOT NULL AND possibleErrorType != ''
            GROUP BY possibleErrorType
            ORDER BY count DESC
            LIMIT 5
            """
        ).fetchall()
        tasks = conn.execute(
            """
            SELECT t.title, COUNT(s.id) AS submissionCount, COALESCE(AVG(s.score), 0) AS averageScore
            FROM tasks t
            LEFT JOIN submissions s ON s.taskId = t.id
            GROUP BY t.id
            ORDER BY submissionCount DESC, t.id
            LIMIT 6
            """
        ).fetchall()

    return response(
        {
            "classId": classId,
            "courseId": courseId,
            "range": {"startTime": startTime, "endTime": endTime},
            "summary": {
                "submissionCount": total,
                "averageScore": round(float(avg_score), 1),
                "commonErrors": [
                    {"possibleErrorType": row["possibleErrorType"], "count": row["count"]} for row in errors
                ],
                "taskAnalysis": [
                    {
                        "title": row["title"],
                        "submissionCount": row["submissionCount"],
                        "averageScore": round(float(row["averageScore"]), 1),
                    }
                    for row in tasks
                ],
            },
            "dataSource": "sqlite",
        }
    )
