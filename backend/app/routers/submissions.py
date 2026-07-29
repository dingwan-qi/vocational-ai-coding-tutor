"""提交路由 — /api/submissions — 核心业务流程"""
import json
from fastapi import APIRouter, Depends, Query
from sqlmodel import Session, select, func
from database.connection import get_session
from database.models.submission import Submission
from database.models.evaluation import EvaluationResult
from database.models.ai_record import AIRecord
from database.models.task import Task
from database.models.user import User
from app.schemas.common import success, error
from app.schemas.submission import SubmissionCreate
from app.middleware.auth_middleware import get_current_user
from app.services.submission_service import SubmissionService

router = APIRouter(prefix="/api/submissions", tags=["提交与测评"])


def _submission_to_public(submission: Submission) -> dict:
    return {
        "id": submission.submissionId,
        "submissionId": submission.submissionId,
        "studentId": str(submission.studentId),
        "learningTaskId": submission.learningTaskId,
        "taskId": str(submission.taskId),
        "taskType": submission.taskType,
        "language": submission.language,
        "sourceCode": submission.sourceCode,
        "submitType": submission.submitType,
        "status": submission.status,
        "score": submission.score,
        "passedCount": submission.passedCount,
        "totalCount": submission.totalCount,
        "executionTime": submission.executionTime,
        "memoryUsage": submission.memoryUsage,
        "errorLine": submission.errorLine,
        "errorMessage": submission.errorMessage,
        "submittedAt": submission.submittedAt.strftime("%Y-%m-%dT%H:%M:%S"),
    }


def _test_case_to_public(item: dict, index: int, expose_hidden: bool = False) -> dict:
    status = str(item.get("status", "")).upper()
    passed = item.get("passed")
    if passed is None:
        passed = status in {"PASSED", "ACCEPTED", "SUCCESS", "OK"}

    case_id = item.get("caseId") or item.get("testCaseId") or item.get("id") or f"case_{index + 1}"
    is_hidden = bool(item.get("isHidden", False))
    input_text = item.get("input", "")
    expected_output = item.get("expectedOutput", "")
    actual_output = item.get("actualOutput", "")
    if is_hidden and not expose_hidden:
        input_text = ""
        expected_output = ""
        actual_output = ""

    return {
        **item,
        "id": str(case_id),
        "caseId": str(case_id),
        "passed": bool(passed),
        "status": status or ("PASSED" if passed else "FAILED"),
        "input": input_text,
        "expectedOutput": expected_output,
        "actualOutput": actual_output,
        "score": item.get("score"),
        "isHidden": is_hidden,
    }


def _evaluation_to_public(
    eval_result: EvaluationResult | None,
    expose_hidden: bool = False,
) -> dict | None:
    if not eval_result:
        return None

    extended = json.loads(eval_result.extendedResults) if eval_result.extendedResults else {}
    raw_test_cases = json.loads(eval_result.testCaseResults) if eval_result.testCaseResults else []
    return {
        "submissionId": eval_result.submissionId,
        "evaluationStatus": eval_result.evaluationStatus,
        "score": eval_result.score,
        "passedCount": eval_result.passedCount,
        "totalCount": eval_result.totalCount,
        "executionTime": eval_result.executionTime,
        "memoryUsage": eval_result.memoryUsage,
        "errorLine": eval_result.errorLine,
        "errorMessage": eval_result.errorMessage,
        "actualOutput": eval_result.actualOutput,
        "expectedOutput": eval_result.expectedOutput,
        "possibleErrorType": eval_result.possibleErrorType,
        "relatedKnowledgePoints": json.loads(eval_result.relatedKnowledgePoints) if eval_result.relatedKnowledgePoints else [],
        "testCaseResults": [
            _test_case_to_public(item, index, expose_hidden=expose_hidden)
            for index, item in enumerate(raw_test_cases)
            if isinstance(item, dict)
        ],
        **extended,
    }


@router.post("")
async def create_submission(
    data: SubmissionCreate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """学生提交代码 — 触发完整流程：保存→测评→AI诊断"""
    # 校验提交类型
    if data.submitType not in ["run", "submit"]:
        return error(400, "submitType 必须为 run 或 submit")

    if data.taskType not in ["algorithm", "database", "frontend", "backend", "project"]:
        return error(400, "无效的 taskType")

    if not data.sourceCode and not data.files:
        return error(400, "代码不能为空")

    # 创建提交并执行流程
    try:
        submission = await SubmissionService.create_submission(
            session, data, current_user.id
        )
    except Exception as e:
        return error(500, f"提交处理失败: {str(e)}")

    # 构建返回数据
    eval_result = session.exec(
        select(EvaluationResult).where(
            EvaluationResult.submissionId == submission.submissionId
        )
    ).first()

    ai_records = session.exec(
        select(AIRecord).where(
            AIRecord.submissionId == submission.submissionId
        ).order_by(AIRecord.createdAt)
    ).all()

    return success(data={
        "id": submission.submissionId,
        "submissionId": submission.submissionId,
        "status": submission.status,
        "score": submission.score,
        "passedCount": submission.passedCount,
        "totalCount": submission.totalCount,
        "executionTime": submission.executionTime,
        "memoryUsage": submission.memoryUsage,
        "errorLine": submission.errorLine,
        "errorMessage": submission.errorMessage,
        "submittedAt": submission.submittedAt.strftime("%Y-%m-%dT%H:%M:%S"),
        "evaluationResult": _evaluation_to_public(
            eval_result,
            expose_hidden=current_user.role != "student",
        ),
        "aiDiagnosis": {
            "diagnosis": ai_records[0].diagnosis if ai_records else "",
            "hintLevel": ai_records[0].hintLevel if ai_records else 1,
            "hint": ai_records[0].hint if ai_records else "",
            "question": ai_records[0].question if ai_records else "",
            "shouldShowCode": ai_records[0].shouldShowCode if ai_records else False,
            "learningSuggestion": ai_records[0].learningSuggestion if ai_records else "",
        } if ai_records else None,
    })


@router.get("")
def list_submissions(
    page: int = Query(1, ge=1),
    pageSize: int = Query(20, ge=1, le=100),
    studentId: str = Query(""),
    taskId: str = Query(""),
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    query = select(Submission)
    if current_user.role == "student":
        query = query.where(Submission.studentId == current_user.id)
    elif studentId and studentId.isdigit():
        query = query.where(Submission.studentId == int(studentId))
    if taskId and taskId.isdigit():
        query = query.where(Submission.taskId == int(taskId))

    total = session.exec(select(func.count()).select_from(query.subquery())).one()
    submissions = session.exec(
        query.order_by(Submission.submittedAt.desc())
        .offset((page - 1) * pageSize)
        .limit(pageSize)
    ).all()

    return success(
        data={
            "items": [_submission_to_public(submission) for submission in submissions],
            "total": total,
            "page": page,
            "pageSize": pageSize,
            "totalPages": (total + pageSize - 1) // pageSize if total else 0,
        }
    )


@router.get("/{submission_id}/evaluation")
def get_submission_evaluation(
    submission_id: str,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    submission = session.exec(
        select(Submission).where(Submission.submissionId == submission_id)
    ).first()
    if not submission:
        return error(404, "提交记录不存在")

    if current_user.role == "student" and submission.studentId != current_user.id:
        return error(403, "无权查看其他学生的提交")

    eval_result = session.exec(
        select(EvaluationResult).where(
            EvaluationResult.submissionId == submission_id
        )
    ).first()
    if not eval_result:
        return error(404, "评测结果不存在")

    return success(
        data=_evaluation_to_public(
            eval_result,
            expose_hidden=current_user.role != "student",
        )
    )


@router.get("/{submission_id}")
def get_submission(
    submission_id: str,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """获取提交详情（含测评结果和AI记录）"""
    submission = session.exec(
        select(Submission).where(Submission.submissionId == submission_id)
    ).first()
    if not submission:
        return error(404, "提交记录不存在")

    # 学生只能看自己的提交
    if current_user.role == "student" and submission.studentId != current_user.id:
        return error(403, "无权查看其他学生的提交")

    eval_result = session.exec(
        select(EvaluationResult).where(
            EvaluationResult.submissionId == submission_id
        )
    ).first()

    ai_records = session.exec(
        select(AIRecord).where(
            AIRecord.submissionId == submission_id
        ).order_by(AIRecord.createdAt)
    ).all()

    return success(data={
        "id": submission.submissionId,
        "submissionId": submission.submissionId,
        "studentId": submission.studentId,
        "learningTaskId": submission.learningTaskId,
        "taskId": submission.taskId,
        "taskType": submission.taskType,
        "language": submission.language,
        "sourceCode": submission.sourceCode,
        "submitType": submission.submitType,
        "status": submission.status,
        "score": submission.score,
        "passedCount": submission.passedCount,
        "totalCount": submission.totalCount,
        "executionTime": submission.executionTime,
        "memoryUsage": submission.memoryUsage,
        "errorLine": submission.errorLine,
        "errorMessage": submission.errorMessage,
        "submittedAt": submission.submittedAt.strftime("%Y-%m-%dT%H:%M:%S"),
        "completedAt": submission.completedAt.strftime("%Y-%m-%dT%H:%M:%S") if submission.completedAt else None,
        "evaluationResult": _evaluation_to_public(
            eval_result,
            expose_hidden=current_user.role != "student",
        ),
        "aiRecords": [
            {
                "id": r.id,
                "recordType": r.recordType,
                "diagnosis": r.diagnosis,
                "errorType": r.errorType,
                "knowledgePoints": json.loads(r.knowledgePoints) if r.knowledgePoints else [],
                "hintLevel": r.hintLevel,
                "hint": r.hint,
                "question": r.question,
                "shouldShowCode": r.shouldShowCode,
                "referenceCode": r.referenceCode,
                "learningSuggestion": r.learningSuggestion,
                "studentQuery": r.studentQuery,
                "aiResponse": r.aiResponse,
                "createdAt": r.createdAt.strftime("%Y-%m-%dT%H:%M:%S"),
            }
            for r in ai_records
        ],
    })


@router.get("/{submission_id}/ai-records")
def get_ai_records(
    submission_id: str,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """获取某次提交的所有AI记录"""
    submission = session.exec(
        select(Submission).where(Submission.submissionId == submission_id)
    ).first()
    if not submission:
        return error(404, "提交记录不存在")

    records = session.exec(
        select(AIRecord).where(
            AIRecord.submissionId == submission_id
        ).order_by(AIRecord.createdAt)
    ).all()

    return success(data=[
        {
            "id": r.id,
            "recordType": r.recordType,
            "diagnosis": r.diagnosis,
            "errorType": r.errorType,
            "knowledgePoints": json.loads(r.knowledgePoints) if r.knowledgePoints else [],
            "hintLevel": r.hintLevel,
            "hint": r.hint,
            "question": r.question,
            "shouldShowCode": r.shouldShowCode,
            "referenceCode": r.referenceCode,
            "learningSuggestion": r.learningSuggestion,
            "studentQuery": r.studentQuery,
            "aiResponse": r.aiResponse,
            "createdAt": r.createdAt.strftime("%Y-%m-%dT%H:%M:%S"),
        }
        for r in records
    ])


@router.post("/{submission_id}/hint")
async def request_hint(
    submission_id: str,
    data: dict,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """请求下一级AI提示"""
    submission = session.exec(
        select(Submission).where(Submission.submissionId == submission_id)
    ).first()
    if not submission:
        return error(404, "提交记录不存在")

    hint_level = data.get("hintLevel", 2)
    if hint_level not in [1, 2, 3, 4, 5]:
        return error(400, "hintLevel 必须为 1~5")

    result = await SubmissionService.request_hint(session, submission, hint_level)
    return success(data=result)


@router.post("/{submission_id}/chat")
async def request_chat(
    submission_id: str,
    data: dict,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """学生追问AI"""
    submission = session.exec(
        select(Submission).where(Submission.submissionId == submission_id)
    ).first()
    if not submission:
        return error(404, "提交记录不存在")

    query = data.get("query", "")
    if not query:
        return error(400, "追问内容不能为空")

    result = await SubmissionService.request_chat(session, submission, query)
    return success(data=result)


@router.post("/{submission_id}/review")
async def request_review(
    submission_id: str,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """请求AI学习复盘"""
    submission = session.exec(
        select(Submission).where(Submission.submissionId == submission_id)
    ).first()
    if not submission:
        return error(404, "提交记录不存在")

    result = await SubmissionService.request_review(session, submission)
    return success(data=result)
