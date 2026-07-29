"""Frontend-facing AI tutor proxy routes."""
import json
from datetime import datetime
from uuid import uuid4

import httpx
from fastapi import APIRouter, Depends, Query
from sqlmodel import Session, select

from app.config import settings
from app.middleware.auth_middleware import get_current_user
from app.schemas.common import error, success
from database.connection import get_session
from database.models.ai_record import AIRecord
from database.models.evaluation import EvaluationResult
from database.models.submission import Submission
from database.models.task import Task
from database.models.user import User

router = APIRouter(prefix="/api/ai", tags=["AI助教"])


def _json_list(value) -> list:
    if isinstance(value, list):
        return value
    if not value:
        return []
    try:
        parsed = json.loads(value)
        return parsed if isinstance(parsed, list) else []
    except Exception:
        return []


def _knowledge_point_names(value) -> list[str]:
    names: list[str] = []
    for item in _json_list(value):
        if isinstance(item, dict):
            name = item.get("knowledgePointName") or item.get("name") or item.get("knowledgePointId")
            if name:
                names.append(str(name))
        elif item:
            names.append(str(item))
    return names


def _student_safe_test_cases(value) -> list[dict]:
    safe_cases = []
    for index, item in enumerate(_json_list(value)):
        if not isinstance(item, dict):
            continue
        is_hidden = bool(item.get("isHidden", False))
        case_id = item.get("caseId") or item.get("testCaseId") or item.get("id") or f"case_{index + 1}"
        safe_item = {
            "caseId": str(case_id),
            "status": item.get("status", ""),
            "passed": item.get("passed"),
            "score": item.get("score"),
            "isHidden": is_hidden,
        }
        if not is_hidden:
            safe_item.update(
                {
                    "input": item.get("input", ""),
                    "expectedOutput": item.get("expectedOutput", ""),
                    "actualOutput": item.get("actualOutput", ""),
                }
            )
        safe_cases.append(safe_item)
    return safe_cases


def _infer_language(message: str) -> tuple[str, str]:
    text = message.lower()
    if any(word in text for word in ["sql", "select", "join", "where", "数据库"]):
        return "database", "sql"
    if any(word in text for word in ["html", "css", "javascript", "js", "前端", "页面"]):
        return "frontend", "html-css-js"
    if any(word in text for word in ["fastapi", "接口", "后端", "api"]):
        return "backend", "fastapi"
    if "spring" in text or "springboot" in text:
        return "backend", "springboot"
    if "java" in text:
        return "algorithm", "java"
    if "c++" in text or "cpp" in text:
        return "algorithm", "cpp"
    if "c语言" in text or " c " in f" {text} ":
        return "algorithm", "c"
    return "algorithm", "python"


def _generic_tutor_request(data: dict, current_user: User) -> dict:
    message = data.get("message") or data.get("query") or ""
    task_type, language = _infer_language(message)
    current_hint_level = data.get("currentHintLevel") or data.get("hintLevel") or 1
    return {
        "studentId": str(current_user.id),
        "task": {
            "taskId": "general_ai_assistant",
            "title": "通用编程问题答疑",
            "taskType": task_type,
            "language": language,
            "difficulty": "basic",
            "description": "学生没有指定某次代码提交，当前是普通编程学习提问。请直接围绕 studentQuestion 回答，不要假设存在隐藏的错误代码。",
            "knowledgePoints": [],
        },
        "submission": {
            "submissionId": "general_chat",
            "sourceCode": "当前没有具体代码提交。学生的问题见 context.studentQuestion。",
        },
        "evaluationResult": {
            "evaluationStatus": "ACCEPTED",
            "score": 0,
            "passedCount": 0,
            "totalCount": 0,
            "errorLine": None,
            "errorMessage": "",
            "actualOutput": "",
            "expectedOutput": "",
            "possibleErrorType": "",
            "relatedKnowledgePoints": [],
            "testCaseResults": [],
        },
        "studentProfile": {
            "level": "beginner",
            "currentHintLevel": current_hint_level,
            "previousErrorCount": 0,
            "hintCount": current_hint_level,
            "weakKnowledgePoints": [],
        },
        "context": {
            "studentQuestion": message,
            "conversationHistory": data.get("conversationHistory", []),
            "attemptCount": 1,
        },
    }


def _submission_tutor_request(
    data: dict,
    current_user: User,
    submission: Submission,
    task: Task | None,
    eval_result: EvaluationResult | None,
) -> dict:
    message = data.get("message") or data.get("query") or ""
    current_hint_level = data.get("currentHintLevel") or data.get("hintLevel") or 1
    task_payload = {
        "taskId": str(task.id if task else submission.taskId),
        "title": task.title if task else "代码提交问题",
        "taskType": task.taskType if task else submission.taskType,
        "language": task.language if task else submission.language,
        "difficulty": task.difficulty if task else "basic",
        "description": task.description if task else "",
        "knowledgePoints": _knowledge_point_names(task.knowledgePoints if task else ""),
    }
    eval_payload = {
        "evaluationStatus": eval_result.evaluationStatus if eval_result else submission.status,
        "score": eval_result.score if eval_result else submission.score,
        "passedCount": eval_result.passedCount if eval_result else submission.passedCount,
        "totalCount": eval_result.totalCount if eval_result else submission.totalCount,
        "executionTime": eval_result.executionTime if eval_result else submission.executionTime,
        "memoryUsage": eval_result.memoryUsage if eval_result else submission.memoryUsage,
        "errorLine": eval_result.errorLine if eval_result else submission.errorLine,
        "errorMessage": eval_result.errorMessage if eval_result else submission.errorMessage,
        "actualOutput": eval_result.actualOutput if eval_result else "",
        "expectedOutput": eval_result.expectedOutput if eval_result else "",
        "possibleErrorType": eval_result.possibleErrorType if eval_result else "",
        "relatedKnowledgePoints": _knowledge_point_names(
            eval_result.relatedKnowledgePoints if eval_result else ""
        ),
        "testCaseResults": _student_safe_test_cases(
            eval_result.testCaseResults if eval_result else ""
        ),
    }
    return {
        "studentId": str(current_user.id),
        "task": task_payload,
        "submission": {
            "submissionId": submission.submissionId,
            "sourceCode": submission.sourceCode or "当前提交没有源代码文本。",
        },
        "evaluationResult": eval_payload,
        "studentProfile": {
            "level": "beginner",
            "currentHintLevel": current_hint_level,
            "previousErrorCount": 1 if submission.status != "ACCEPTED" else 0,
            "hintCount": current_hint_level,
            "weakKnowledgePoints": eval_payload["relatedKnowledgePoints"],
        },
        "context": {
            "studentQuestion": message,
            "conversationHistory": data.get("conversationHistory", []),
            "attemptCount": 1,
        },
    }


def _to_chat_message(data: dict) -> dict:
    content = data.get("response") or data.get("answer") or data.get("hint") or ""
    if not content:
        content = "我没有拿到有效的 AI 回复，请换一种问法再试一次。"

    return {
        "id": f"ai-{uuid4().hex[:10]}",
        "role": "assistant",
        "content": content,
        "hintLevel": data.get("hintLevel", 1),
        "knowledgePoints": data.get("knowledgePoints", []),
        "timestamp": datetime.now().replace(microsecond=0).isoformat(),
    }


def _records_to_chat_messages(records: list[AIRecord]) -> list[dict]:
    messages: list[dict] = []
    for record in records:
        timestamp = record.createdAt.replace(microsecond=0).isoformat()
        if record.recordType == "chat":
            if record.studentQuery:
                messages.append(
                    {
                        "id": f"student-{record.id}",
                        "role": "student",
                        "content": record.studentQuery,
                        "timestamp": timestamp,
                    }
                )
            if record.aiResponse or record.hint:
                messages.append(
                    {
                        "id": f"ai-{record.id}",
                        "role": "assistant",
                        "content": record.aiResponse or record.hint,
                        "hintLevel": record.hintLevel,
                        "knowledgePoints": _json_list(record.knowledgePoints),
                        "timestamp": timestamp,
                    }
                )
        elif record.recordType in {"diagnose", "hint"}:
            content_parts = []
            if record.diagnosis:
                content_parts.append(f"## {record.diagnosis}")
            if record.question:
                content_parts.append(f"**?????** {record.question}")
            if record.hint:
                content_parts.append(record.hint)
            content = "\n\n".join(content_parts).strip()
            if content:
                messages.append(
                    {
                        "id": f"ai-{record.id}",
                        "role": "assistant",
                        "content": content,
                        "hintLevel": record.hintLevel,
                        "knowledgePoints": _json_list(record.knowledgePoints),
                        "timestamp": timestamp,
                    }
                )
    return messages


@router.get("/chat/history/{student_id}")
def get_chat_history(
    student_id: str,
    submissionId: str | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    if current_user.role == "student" and str(current_user.id) != student_id:
        return error(403, "?????????AI??")

    try:
        student_db_id = int(student_id)
    except ValueError:
        return success(data=[])

    query = select(AIRecord).where(AIRecord.studentId == student_db_id)
    if submissionId:
        query = query.where(AIRecord.submissionId == submissionId)
    records = session.exec(query.order_by(AIRecord.createdAt)).all()
    return success(data=_records_to_chat_messages(records))


@router.post("/chat")
async def chat(
    data: dict,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    submission_id = data.get("submissionId")
    if submission_id:
        submission = session.exec(
            select(Submission).where(Submission.submissionId == submission_id)
        ).first()
        if not submission:
            return error(404, "提交记录不存在")
        if current_user.role == "student" and submission.studentId != current_user.id:
            return error(403, "无权查看其他学生的提交")
        task = session.get(Task, submission.taskId)
        eval_result = session.exec(
            select(EvaluationResult).where(
                EvaluationResult.submissionId == submission.submissionId
            )
        ).first()
        request_body = _submission_tutor_request(data, current_user, submission, task, eval_result)
    else:
        request_body = _generic_tutor_request(data, current_user)

    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{settings.AI_SERVICE_URL}/api/ai/chat",
                json=request_body,
            )
            response.raise_for_status()
            payload = response.json()
            ai_data = payload.get("data", payload)
    except Exception:
        ai_data = {
            "response": "我现在没有拿到 AI 服务的有效回复。你可以把题目、代码和报错信息一起发给我，我会按这些信息给出排查方向。",
            "hintLevel": data.get("currentHintLevel") or 1,
        }

    chat_message = _to_chat_message(ai_data)

    if submission_id:
        ai_record = AIRecord(
            submissionId=submission_id,
            studentId=current_user.id,
            recordType="chat",
            studentQuery=data.get("message") or data.get("query") or "",
            aiResponse=chat_message.get("content", ""),
            hintLevel=chat_message.get("hintLevel", data.get("currentHintLevel") or 1),
            hint=chat_message.get("content", ""),
            knowledgePoints=json.dumps(chat_message.get("knowledgePoints", []), ensure_ascii=False),
            shouldShowCode=bool(ai_data.get("shouldShowCode", False)),
            referenceCode=ai_data.get("referenceCode", ""),
            rawResponse=json.dumps(ai_data, ensure_ascii=False),
        )
        session.add(ai_record)
        session.commit()
        session.refresh(ai_record)
        chat_message["id"] = f"ai-{ai_record.id}"
        chat_message["timestamp"] = ai_record.createdAt.replace(microsecond=0).isoformat()

    return success(data=chat_message)


@router.get("/diagnose/{submission_id}")
def get_diagnosis(
    submission_id: str,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    submission = session.exec(
        select(Submission).where(Submission.submissionId == submission_id)
    ).first()
    if submission:
        if current_user.role == "student" and submission.studentId != current_user.id:
            return error(403, "无权查看其他学生的提交")
        record = session.exec(
            select(AIRecord)
            .where(AIRecord.submissionId == submission_id)
            .where(AIRecord.recordType == "diagnose")
            .order_by(AIRecord.createdAt.desc())
        ).first()
        if record:
            return success(
                data={
                    "id": str(record.id),
                    "submissionId": submission_id,
                    "diagnosis": record.diagnosis,
                    "errorType": record.errorType,
                    "knowledgePoints": _json_list(record.knowledgePoints),
                    "hintLevel": record.hintLevel,
                    "hint": record.hint,
                    "question": record.question,
                    "shouldShowCode": record.shouldShowCode,
                    "referenceCode": record.referenceCode,
                    "learningSuggestion": record.learningSuggestion,
                    "createdAt": record.createdAt.strftime("%Y-%m-%dT%H:%M:%S"),
                }
            )

    return success(
        data={
            "id": f"diag-{submission_id}",
            "submissionId": submission_id,
            "diagnosis": "可以先查看本次提交的评测结果和错误信息",
            "errorType": "",
            "knowledgePoints": [],
            "hintLevel": 1,
            "hint": "建议从题目要求、输入输出格式、边界条件和实际报错四个方面排查。",
            "question": "你的代码输出和题目期望输出具体差在哪里？",
            "shouldShowCode": False,
            "learningSuggestion": "把题目、代码、报错或测试用例结果放在一起分析，建议会更准确。",
            "createdAt": datetime.now().replace(microsecond=0).isoformat(),
        }
    )


@router.get("/review/{submission_id}")
def get_review(
    submission_id: str,
    current_user: User = Depends(get_current_user),
):
    return success(
        data={
            "submissionId": submission_id,
            "summary": "本次复盘需要结合具体提交记录和评测结果查看。",
            "strengths": ["已经完成了一次代码提交或问题追问"],
            "weaknesses": ["需要补充具体错误现象，便于定位原因"],
            "codeSuggestions": ["检查输入输出格式、边界条件和异常分支"],
            "nextSteps": ["重新运行测试用例，并根据失败用例逐步定位"],
        }
    )
