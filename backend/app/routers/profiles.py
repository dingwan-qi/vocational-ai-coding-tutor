"""Profile and recommendation proxy routes."""
from __future__ import annotations

import json
from collections import defaultdict
from datetime import datetime
from math import ceil
from statistics import mean
from typing import Any

from fastapi import APIRouter, Depends
from sqlmodel import Session, select

from app.middleware.auth_middleware import get_current_user
from app.schemas.common import error, success
from app.services.client_service import service_client
from database.connection import get_session
from database.models.evaluation import EvaluationResult
from database.models.submission import Submission
from database.models.task import Task
from database.models.user import User

router = APIRouter(tags=["\u5b66\u4e60\u753b\u50cf"])


def _json_list(value: Any) -> list:
    if isinstance(value, list):
        return value
    if not value:
        return []
    try:
        parsed = json.loads(value)
        return parsed if isinstance(parsed, list) else []
    except Exception:
        return []


def _point_name(item: Any) -> str:
    if isinstance(item, dict):
        return str(
            item.get("knowledgePointName")
            or item.get("name")
            or item.get("knowledgePointId")
            or "\u4ee3\u7801\u8c03\u8bd5"
        )
    return str(item or "\u4ee3\u7801\u8c03\u8bd5")


def _normalize_member5_profile(student_id: str, result: dict) -> dict:
    weak_points = result.get("weakKnowledgePoints") or []
    mastered_points = result.get("masteredKnowledgePoints") or []

    knowledge_mastery = []
    for point in weak_points:
        knowledge_mastery.append(
            {
                "knowledgePoint": point.get("knowledgePointName", "\u8584\u5f31\u77e5\u8bc6\u70b9"),
                "mastery": 45,
                "correctRate": 50,
                "hintCount": 2,
                "errorCount": 2,
                "lastPracticed": "2026-07-27T10:00:00",
            }
        )
    for point in mastered_points:
        knowledge_mastery.append(
            {
                "knowledgePoint": point.get("knowledgePointName", "\u5df2\u638c\u63e1\u77e5\u8bc6\u70b9"),
                "mastery": 82,
                "correctRate": 88,
                "hintCount": 0,
                "errorCount": 0,
                "lastPracticed": "2026-07-27T10:00:00",
            }
        )

    return {
        "studentId": student_id,
        "overallLevel": result.get("overallLevel", "beginner"),
        "overallScore": result.get("overallScore", 0),
        "knowledgeMastery": knowledge_mastery,
        "abilityDimensions": result.get("abilityDimensions", []),
        "totalSubmissions": result.get("totalSubmissions", 0),
        "acceptedSubmissions": result.get("acceptedSubmissions", 0),
        "acceptedRate": result.get("acceptedRate", 0),
        "avgAttempts": result.get("avgAttempts", 0),
        "learningHours": result.get("learningHours", 0),
        "updatedAt": result.get("updatedAt", datetime.now().replace(microsecond=0).isoformat()),
    }


def _build_profile_from_submissions(student_id: str, session: Session, fallback: dict) -> dict:
    try:
        student_db_id = int(student_id)
    except ValueError:
        student_db_id = -1

    submissions = session.exec(
        select(Submission).where(Submission.studentId == student_db_id).order_by(Submission.submittedAt.desc())
    ).all()

    if not submissions:
        profile = _normalize_member5_profile(student_id, fallback)
        if not profile["knowledgeMastery"]:
            profile["knowledgeMastery"] = [
                {
                    "knowledgePoint": "\u4ee3\u7801\u8c03\u8bd5",
                    "mastery": 45,
                    "correctRate": 50,
                    "hintCount": 1,
                    "errorCount": 1,
                    "lastPracticed": datetime.now().replace(microsecond=0).isoformat(),
                },
                {
                    "knowledgePoint": "\u5faa\u73af\u7ed3\u6784",
                    "mastery": 70,
                    "correctRate": 75,
                    "hintCount": 0,
                    "errorCount": 0,
                    "lastPracticed": datetime.now().replace(microsecond=0).isoformat(),
                },
            ]
        if not profile["abilityDimensions"]:
            profile["abilityDimensions"] = _default_dimensions(profile["overallScore"] or 50)
        return profile

    eval_by_submission: dict[str, EvaluationResult] = {}
    for sub in submissions:
        eval_record = session.exec(
            select(EvaluationResult).where(EvaluationResult.submissionId == sub.submissionId)
        ).first()
        if eval_record:
            eval_by_submission[sub.submissionId] = eval_record

    total = len(submissions)
    accepted = sum(1 for sub in submissions if sub.status == "ACCEPTED")
    scores = [int(sub.score or 0) for sub in submissions]
    overall_score = round(mean(scores)) if scores else 0
    accepted_rate = round(accepted / total * 100, 1) if total else 0
    avg_attempts = round(total / max(1, len({sub.taskId for sub in submissions})), 1)
    latest = max((sub.completedAt or sub.submittedAt for sub in submissions), default=datetime.now())

    kp_stats: dict[str, dict[str, Any]] = defaultdict(lambda: {"attempts": 0, "score": 0, "errors": 0, "hints": 0, "last": latest})
    task_type_scores: dict[str, list[int]] = defaultdict(list)

    for sub in submissions:
        eval_record = eval_by_submission.get(sub.submissionId)
        task = session.get(Task, sub.taskId)
        points = []
        if task:
            points.extend(_point_name(item) for item in _json_list(task.knowledgePoints))
        if eval_record:
            points.extend(_point_name(item) for item in _json_list(eval_record.relatedKnowledgePoints))
        if not points:
            points = ["\u4ee3\u7801\u8c03\u8bd5"]

        unique_points = list(dict.fromkeys(points))
        score = int(sub.score or 0)
        task_type_scores[sub.taskType or "algorithm"].append(score)
        for name in unique_points:
            kp_stats[name]["attempts"] += 1
            kp_stats[name]["score"] += score
            kp_stats[name]["errors"] += 0 if sub.status == "ACCEPTED" else 1
            kp_stats[name]["last"] = max(kp_stats[name]["last"], sub.completedAt or sub.submittedAt)

    knowledge_mastery = []
    for name, stat in kp_stats.items():
        attempts = max(1, stat["attempts"])
        mastery = round(stat["score"] / attempts)
        correct_rate = round((attempts - stat["errors"]) / attempts * 100)
        knowledge_mastery.append(
            {
                "knowledgePoint": name,
                "mastery": mastery,
                "correctRate": correct_rate,
                "hintCount": stat["hints"],
                "errorCount": stat["errors"],
                "lastPracticed": stat["last"].replace(microsecond=0).isoformat(),
            }
        )
    knowledge_mastery.sort(key=lambda item: (item["mastery"], -item["errorCount"]))

    ability_dimensions = _dimensions_from_scores(overall_score, task_type_scores, accepted_rate)

    if overall_score >= 85:
        overall_level = "advanced"
    elif overall_score >= 60:
        overall_level = "intermediate"
    else:
        overall_level = "beginner"

    return {
        "studentId": student_id,
        "overallLevel": overall_level,
        "overallScore": overall_score,
        "knowledgeMastery": knowledge_mastery,
        "abilityDimensions": ability_dimensions,
        "totalSubmissions": total,
        "acceptedSubmissions": accepted,
        "acceptedRate": accepted_rate,
        "avgAttempts": avg_attempts,
        "learningHours": round(max(0.1, total * 0.12), 1),
        "updatedAt": latest.replace(microsecond=0).isoformat(),
    }


def _default_dimensions(score: int) -> list[dict]:
    return [
        {"dimension": "programming", "score": score, "label": "\u7f16\u7a0b\u57fa\u7840"},
        {"dimension": "database", "score": max(0, score - 10), "label": "\u6570\u636e\u5e93"},
        {"dimension": "frontend", "score": max(0, score - 15), "label": "\u524d\u7aef\u5f00\u53d1"},
        {"dimension": "backend", "score": max(0, score - 12), "label": "\u540e\u7aef\u63a5\u53e3"},
        {"dimension": "debugging", "score": score, "label": "\u8c03\u8bd5\u80fd\u529b"},
        {"dimension": "independentProblemSolving", "score": max(0, score - 5), "label": "\u72ec\u7acb\u89e3\u9898"},
    ]


def _dimensions_from_scores(overall_score: int, task_type_scores: dict[str, list[int]], accepted_rate: float) -> list[dict]:
    def avg(task_type: str, fallback: int) -> int:
        values = task_type_scores.get(task_type) or []
        return round(mean(values)) if values else fallback

    return [
        {"dimension": "programming", "score": avg("algorithm", overall_score), "label": "\u7f16\u7a0b\u57fa\u7840"},
        {"dimension": "database", "score": avg("database", max(0, overall_score - 8)), "label": "\u6570\u636e\u5e93"},
        {"dimension": "frontend", "score": avg("frontend", max(0, overall_score - 12)), "label": "\u524d\u7aef\u5f00\u53d1"},
        {"dimension": "backend", "score": avg("backend", max(0, overall_score - 10)), "label": "\u540e\u7aef\u63a5\u53e3"},
        {"dimension": "debugging", "score": max(0, min(100, round((overall_score + accepted_rate) / 2))), "label": "\u8c03\u8bd5\u80fd\u529b"},
        {"dimension": "independentProblemSolving", "score": round(accepted_rate), "label": "\u72ec\u7acb\u89e3\u9898"},
    ]


def _normalize_recommendations(result: dict) -> dict:
    recommendations = result.get("recommendations", result if isinstance(result, list) else [])
    normalized = []
    for rec in recommendations:
        normalized.append(
            {
                "taskId": rec.get("taskId", "task_loop_002"),
                "title": rec.get("title", "\u63a8\u8350\u7ec3\u4e60"),
                "taskType": rec.get("taskType", "algorithm"),
                "difficulty": rec.get("difficulty", "basic"),
                "knowledgePoints": rec.get(
                    "knowledgePoints",
                    [{"knowledgePointId": "loop_boundary", "knowledgePointName": "\u5faa\u73af\u8fb9\u754c"}],
                ),
                "reason": rec.get("reason", "\u6839\u636e\u5f53\u524d\u8584\u5f31\u77e5\u8bc6\u70b9\u63a8\u8350\u7ec3\u4e60"),
                "priority": rec.get("priority", 1),
            }
        )
    return {"recommendations": normalized}


@router.get("/api/profiles/{student_id}")
async def get_profile(
    student_id: str,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    effective_student_id = str(current_user.id) if current_user.role == "student" else student_id

    member5_result = await service_client.get_profile(effective_student_id)
    return success(data=_build_profile_from_submissions(effective_student_id, session, member5_result or {}))


@router.get("/api/recommendations/{student_id}")
async def get_recommendations(
    student_id: str,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    effective_student_id = str(current_user.id) if current_user.role == "student" else student_id

    result = await service_client.get_recommendations(effective_student_id)
    return success(data=_normalize_recommendations(result or {}))



