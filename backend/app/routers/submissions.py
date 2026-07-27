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
        "evaluationResult": {
            "evaluationStatus": eval_result.evaluationStatus if eval_result else "PENDING",
            "score": eval_result.score if eval_result else 0,
            "passedCount": eval_result.passedCount if eval_result else 0,
            "totalCount": eval_result.totalCount if eval_result else 0,
            "testCaseResults": json.loads(eval_result.testCaseResults) if eval_result and eval_result.testCaseResults else [],
            "possibleErrorType": eval_result.possibleErrorType if eval_result else "",
            "relatedKnowledgePoints": json.loads(eval_result.relatedKnowledgePoints) if eval_result and eval_result.relatedKnowledgePoints else [],
        } if eval_result else None,
        "aiDiagnosis": {
            "diagnosis": ai_records[0].diagnosis if ai_records else "",
            "hintLevel": ai_records[0].hintLevel if ai_records else 1,
            "hint": ai_records[0].hint if ai_records else "",
            "question": ai_records[0].question if ai_records else "",
            "shouldShowCode": ai_records[0].shouldShowCode if ai_records else False,
            "learningSuggestion": ai_records[0].learningSuggestion if ai_records else "",
        } if ai_records else None,
    })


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
        "evaluationResult": {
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
            "testCaseResults": json.loads(eval_result.testCaseResults) if eval_result.testCaseResults else [],
            "extendedResults": json.loads(eval_result.extendedResults) if eval_result.extendedResults else {},
        } if eval_result else None,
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
