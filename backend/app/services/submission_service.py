"""提交核心业务服务 — 串联 提交→测评→AI 的核心流程"""
import json
from datetime import datetime
from typing import Optional
from sqlmodel import Session, select
from database.models.submission import Submission
from database.models.evaluation import EvaluationResult
from database.models.ai_record import AIRecord
from database.models.ability import HintUsageLog
from database.models.task import LearningTask, Task, TestCase
from app.schemas.submission import SubmissionCreate
from app.schemas.evaluation import EvaluationRequest
from app.schemas.ai import (
    AIDiagnoseRequest, AIDiagnoseResponse, AIStudentProfile,
    AIHintRequest, AIReviewRequest, AIChatRequest,
)
from app.services.client_service import service_client


class SubmissionService:
    """提交业务服务"""

    @staticmethod
    def generate_submission_id() -> str:
        now = datetime.now()
        return f"sub_{now.strftime('%Y%m%d%H%M%S')}_{now.microsecond:06d}"

    @staticmethod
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

    @staticmethod
    def _knowledge_point_names(value) -> list[str]:
        names: list[str] = []
        for item in SubmissionService._json_list(value):
            if isinstance(item, dict):
                name = item.get("knowledgePointName") or item.get("name") or item.get("knowledgePointId")
                if name:
                    names.append(str(name))
            elif item:
                names.append(str(item))
        return names

    @staticmethod
    async def create_submission(
        session: Session, data: SubmissionCreate, student_db_id: int
    ) -> Submission:
        """创建提交并执行完整流程：保存→测评→AI诊断"""
        submission_id = SubmissionService.generate_submission_id()

        # 1. 获取任务信息和测试用例
        task = session.get(Task, int(data.taskId)) if str(data.taskId).isdigit() else None
        if not task:
            raise ValueError("题目不存在")

        learning_task_id = data.learningTaskId
        if learning_task_id is None:
            learning_task = session.exec(
                select(LearningTask).where(LearningTask.taskId == task.id)
            ).first()
            if not learning_task:
                learning_task = LearningTask(
                    taskId=task.id,
                    courseId=task.courseId,
                    title=task.title,
                    description=task.description[:2000] if task.description else "",
                )
                session.add(learning_task)
                session.commit()
                session.refresh(learning_task)
            learning_task_id = learning_task.id

        test_cases = session.exec(
            select(TestCase).where(TestCase.taskId == task.id)
        ).all()

        # 2. 创建提交记录
        submission = Submission(
            submissionId=submission_id,
            studentId=student_db_id,
            learningTaskId=learning_task_id,
            taskId=int(data.taskId),
            taskType=data.taskType,
            language=data.language,
            sourceCode=data.sourceCode,
            files=json.dumps([f.model_dump() for f in data.files]) if data.files else "[]",
            submitType=data.submitType,
            status="RUNNING",
        )
        session.add(submission)
        session.commit()
        session.refresh(submission)

        # 3. 调用综合测评模块（成员二）
        eval_request = EvaluationRequest(
            submissionId=submission_id,
            taskId=data.taskId,
            taskType=data.taskType,
            language=data.language,
            sourceCode=data.sourceCode,
            timeLimit=task.timeLimit if task else 2000,
            memoryLimit=task.memoryLimit if task else 128,
            testCases=[
                {
                    "input": tc.input,
                    "expectedOutput": tc.expectedOutput,
                    "score": tc.score,
                    "isHidden": tc.isHidden,
                }
                for tc in test_cases
            ],
        )
        eval_result_data = await service_client.call_evaluation(eval_request)

        # 4. 保存测评结果
        extended = {}
        for key in ["expectedColumns", "actualColumns", "expectedRowCount",
                     "actualRowCount", "checks", "apiResults"]:
            if key in eval_result_data and eval_result_data[key] is not None:
                extended[key] = eval_result_data[key]

        eval_record = EvaluationResult(
            submissionId=submission_id,
            evaluationStatus=eval_result_data.get("evaluationStatus", "SYSTEM_ERROR"),
            score=eval_result_data.get("score", 0),
            passedCount=eval_result_data.get("passedCount", 0),
            totalCount=eval_result_data.get("totalCount", len(test_cases)),
            executionTime=eval_result_data.get("executionTime", 0),
            memoryUsage=eval_result_data.get("memoryUsage", 0.0),
            errorLine=eval_result_data.get("errorLine", 0),
            errorMessage=eval_result_data.get("errorMessage", ""),
            actualOutput=eval_result_data.get("actualOutput", ""),
            expectedOutput=eval_result_data.get("expectedOutput", ""),
            possibleErrorType=eval_result_data.get("possibleErrorType", ""),
            relatedKnowledgePoints=json.dumps(
                eval_result_data.get("relatedKnowledgePoints", [])
            ),
            testCaseResults=json.dumps(eval_result_data.get("testCaseResults", [])),
            extendedResults=json.dumps(extended),
            rawResult=json.dumps(eval_result_data),
        )
        session.add(eval_record)

        # 5. 更新提交状态
        submission.status = eval_record.evaluationStatus
        submission.score = eval_record.score
        submission.passedCount = eval_record.passedCount
        submission.totalCount = eval_record.totalCount
        submission.executionTime = eval_record.executionTime
        submission.memoryUsage = eval_record.memoryUsage
        submission.errorLine = eval_record.errorLine
        submission.errorMessage = eval_record.errorMessage
        submission.completedAt = datetime.now()
        session.add(submission)
        session.commit()
        session.refresh(submission)

        # 6. 正式提交(submitType=submit)时调用AI助教诊断
        ai_record = None
        if data.submitType == "submit":
            ai_record = await SubmissionService.call_ai_diagnose(
                session, submission, eval_record, task
            )

        session.refresh(submission)
        return submission

    @staticmethod
    async def call_ai_diagnose(
        session: Session,
        submission: Submission,
        eval_record: EvaluationResult,
        task: Optional[Task],
    ) -> AIRecord:
        """调用AI助教诊断并保存记录"""
        # 构建任务快照
        task_snapshot = {}
        if task:
            task_snapshot = {
                "taskId": str(task.id),
                "title": task.title,
                "description": task.description,
                "taskType": task.taskType,
                "language": task.language,
                "difficulty": task.difficulty,
                "knowledgePoints": SubmissionService._knowledge_point_names(task.knowledgePoints),
            }

        # 构建测评快照
        eval_snapshot = {
            "evaluationStatus": eval_record.evaluationStatus,
            "score": eval_record.score,
            "passedCount": eval_record.passedCount,
            "totalCount": eval_record.totalCount,
            "errorLine": eval_record.errorLine,
            "errorMessage": eval_record.errorMessage,
            "actualOutput": eval_record.actualOutput,
            "expectedOutput": eval_record.expectedOutput,
            "possibleErrorType": eval_record.possibleErrorType,
            "relatedKnowledgePoints": SubmissionService._knowledge_point_names(eval_record.relatedKnowledgePoints),
            "testCaseResults": SubmissionService._json_list(eval_record.testCaseResults),
        }

        ai_request = AIDiagnoseRequest(
            studentId=str(submission.studentId),
            task=task_snapshot,
            submission={
                "submissionId": submission.submissionId,
                "taskType": submission.taskType,
                "language": submission.language,
                "sourceCode": submission.sourceCode,
                "submitType": submission.submitType,
            },
            evaluationResult=eval_snapshot,
            studentProfile=AIStudentProfile(
                level="beginner",
                currentHintLevel=1,
                previousErrorCount=0,
            ),
        )
        ai_result = await service_client.call_ai_diagnose(ai_request)

        # 保存AI记录
        ai_record = AIRecord(
            submissionId=submission.submissionId,
            studentId=submission.studentId,
            recordType="diagnose",
            taskSnapshot=json.dumps(task_snapshot),
            evaluationSnapshot=json.dumps(eval_snapshot),
            studentLevel="beginner",
            hintLevel=ai_result.get("hintLevel", 1),
            diagnosis=ai_result.get("diagnosis", ""),
            errorType=ai_result.get("errorType", ""),
            knowledgePoints=json.dumps(ai_result.get("knowledgePoints", [])),
            hint=ai_result.get("hint", ""),
            question=ai_result.get("question", ""),
            shouldShowCode=ai_result.get("shouldShowCode", False),
            learningSuggestion=ai_result.get("learningSuggestion", ""),
            referenceCode=ai_result.get("referenceCode", ""),
            rawResponse=json.dumps(ai_result),
        )
        session.add(ai_record)
        session.commit()
        session.refresh(ai_record)

        # 记录提示使用
        hint_log = HintUsageLog(
            studentId=submission.studentId,
            submissionId=submission.submissionId,
            aiRecordId=ai_record.id,
            hintLevel=ai_result.get("hintLevel", 1),
            hintType="diagnose",
        )
        session.add(hint_log)
        session.commit()

        return ai_record

    @staticmethod
    async def request_hint(
        session: Session, submission: Submission, hint_level: int
    ) -> dict:
        """请求指定级别的提示"""
        task = session.get(Task, submission.taskId)

        task_snapshot = {}
        if task:
            task_snapshot = {
                "taskId": str(task.id),
                "title": task.title,
                "description": task.description,
                "taskType": task.taskType,
                "language": task.language,
                "difficulty": task.difficulty,
                "knowledgePoints": SubmissionService._knowledge_point_names(task.knowledgePoints),
            }

        eval_record = session.exec(
            select(EvaluationResult).where(
                EvaluationResult.submissionId == submission.submissionId
            )
        ).first()

        eval_snapshot = {}
        if eval_record:
            eval_snapshot = {
                "evaluationStatus": eval_record.evaluationStatus,
                "score": eval_record.score,
                "passedCount": eval_record.passedCount,
                "totalCount": eval_record.totalCount,
                "executionTime": eval_record.executionTime,
                "memoryUsage": eval_record.memoryUsage,
                "errorLine": eval_record.errorLine,
                "errorMessage": eval_record.errorMessage,
                "actualOutput": eval_record.actualOutput,
                "expectedOutput": eval_record.expectedOutput,
                "possibleErrorType": eval_record.possibleErrorType,
                "relatedKnowledgePoints": SubmissionService._knowledge_point_names(eval_record.relatedKnowledgePoints),
                "testCaseResults": SubmissionService._json_list(eval_record.testCaseResults),
            }

        ai_request = AIHintRequest(
            studentId=str(submission.studentId),
            submissionId=submission.submissionId,
            task=task_snapshot,
            submission={
                "submissionId": submission.submissionId,
                "taskType": submission.taskType,
                "language": submission.language,
                "sourceCode": submission.sourceCode,
            },
            evaluationResult=eval_snapshot,
            studentProfile=AIStudentProfile(
                level="beginner",
                currentHintLevel=hint_level,
            ),
            requestedHintLevel=hint_level,
        )
        ai_result = await service_client.call_ai_hint(ai_request)

        # 保存AI记录
        ai_record = AIRecord(
            submissionId=submission.submissionId,
            studentId=submission.studentId,
            recordType="hint",
            taskSnapshot=json.dumps(task_snapshot),
            evaluationSnapshot=json.dumps(eval_snapshot),
            hintLevel=ai_result.get("hintLevel", hint_level),
            hint=ai_result.get("hint", ""),
            question=ai_result.get("question", ""),
            shouldShowCode=ai_result.get("shouldShowCode", False),
            referenceCode=ai_result.get("referenceCode", ""),
            rawResponse=json.dumps(ai_result),
        )
        session.add(ai_record)

        hint_log = HintUsageLog(
            studentId=submission.studentId,
            submissionId=submission.submissionId,
            aiRecordId=ai_record.id,
            hintLevel=ai_result.get("hintLevel", hint_level),
            hintType="hint",
        )
        session.add(hint_log)
        session.commit()

        return ai_result

    @staticmethod
    async def request_review(
        session: Session, submission: Submission
    ) -> dict:
        """请求学习复盘"""
        task = session.get(Task, submission.taskId)
        eval_record = session.exec(
            select(EvaluationResult).where(
                EvaluationResult.submissionId == submission.submissionId
            )
        ).first()

        # 获取历史AI记录
        prev_records = session.exec(
            select(AIRecord).where(
                AIRecord.submissionId == submission.submissionId
            ).order_by(AIRecord.createdAt)
        ).all()

        previous_ai_records = [
            {
                "diagnosis": r.diagnosis,
                "hint": r.hint,
                "hintLevel": r.hintLevel,
            }
            for r in prev_records
        ]

        ai_request = AIReviewRequest(
            studentId=str(submission.studentId),
            submissionId=submission.submissionId,
            task={
                "taskId": str(task.id),
                "title": task.title,
                "description": task.description,
                "taskType": task.taskType,
                "language": task.language,
                "difficulty": task.difficulty,
                "knowledgePoints": SubmissionService._knowledge_point_names(task.knowledgePoints),
            } if task else {},
            submission={
                "submissionId": submission.submissionId,
                "taskType": submission.taskType,
                "language": submission.language,
                "sourceCode": submission.sourceCode,
            },
            evaluationResult={
                "evaluationStatus": eval_record.evaluationStatus if eval_record else "",
                "score": eval_record.score if eval_record else 0,
                "passedCount": eval_record.passedCount if eval_record else 0,
                "totalCount": eval_record.totalCount if eval_record else 0,
                "executionTime": eval_record.executionTime if eval_record else 0,
                "memoryUsage": eval_record.memoryUsage if eval_record else 0,
                "errorLine": eval_record.errorLine if eval_record else 0,
                "errorMessage": eval_record.errorMessage if eval_record else "",
                "actualOutput": eval_record.actualOutput if eval_record else "",
                "expectedOutput": eval_record.expectedOutput if eval_record else "",
                "possibleErrorType": eval_record.possibleErrorType if eval_record else "",
                "relatedKnowledgePoints": SubmissionService._knowledge_point_names(eval_record.relatedKnowledgePoints) if eval_record else [],
                "testCaseResults": SubmissionService._json_list(eval_record.testCaseResults) if eval_record else [],
            },
            context={"previousAIRecords": previous_ai_records},
            previousAIRecords=previous_ai_records,
        )
        ai_result = await service_client.call_ai_review(ai_request)
        learning_suggestion = (
            ai_result.get("learningSuggestion")
            or ai_result.get("codeSuggestions")
            or ""
        )
        if not isinstance(learning_suggestion, str):
            learning_suggestion = json.dumps(learning_suggestion, ensure_ascii=False)

        ai_record = AIRecord(
            submissionId=submission.submissionId,
            studentId=submission.studentId,
            recordType="review",
            diagnosis=ai_result.get("summary", ""),
            learningSuggestion=learning_suggestion,
            rawResponse=json.dumps(ai_result),
        )
        session.add(ai_record)
        session.commit()

        return ai_result

    @staticmethod
    async def request_chat(
        session: Session, submission: Submission, query: str
    ) -> dict:
        """学生追问AI — 调用 POST /api/ai/chat"""
        task = session.get(Task, submission.taskId)
        eval_record = session.exec(
            select(EvaluationResult).where(
                EvaluationResult.submissionId == submission.submissionId
            )
        ).first()

        # 获取历史对话
        prev_records = session.exec(
            select(AIRecord).where(
                AIRecord.submissionId == submission.submissionId
            ).order_by(AIRecord.createdAt)
        ).all()

        conversation_history = []
        for r in prev_records:
            if r.studentQuery and r.aiResponse:
                conversation_history.append({
                    "role": "student",
                    "content": r.studentQuery,
                })
                conversation_history.append({
                    "role": "ai",
                    "content": r.aiResponse,
                })

        ai_request = AIChatRequest(
            studentId=str(submission.studentId),
            submissionId=submission.submissionId,
            query=query,
            task={
                "taskId": str(task.id),
                "title": task.title,
                "description": task.description,
                "taskType": task.taskType,
                "language": task.language,
                "difficulty": task.difficulty,
                "knowledgePoints": SubmissionService._knowledge_point_names(task.knowledgePoints),
            } if task else {},
            submission={
                "submissionId": submission.submissionId,
                "taskType": submission.taskType,
                "language": submission.language,
                "sourceCode": submission.sourceCode,
            },
            evaluationResult={
                "evaluationStatus": eval_record.evaluationStatus if eval_record else "",
                "score": eval_record.score if eval_record else 0,
                "passedCount": eval_record.passedCount if eval_record else 0,
                "totalCount": eval_record.totalCount if eval_record else 0,
                "executionTime": eval_record.executionTime if eval_record else 0,
                "memoryUsage": eval_record.memoryUsage if eval_record else 0,
                "errorLine": eval_record.errorLine if eval_record else 0,
                "errorMessage": eval_record.errorMessage if eval_record else "",
                "actualOutput": eval_record.actualOutput if eval_record else "",
                "expectedOutput": eval_record.expectedOutput if eval_record else "",
                "possibleErrorType": eval_record.possibleErrorType if eval_record else "",
                "relatedKnowledgePoints": SubmissionService._knowledge_point_names(eval_record.relatedKnowledgePoints) if eval_record else [],
                "testCaseResults": SubmissionService._json_list(eval_record.testCaseResults) if eval_record else [],
            } if eval_record else {},
            context={
                "studentQuestion": query,
                "conversationHistory": conversation_history,
            },
            conversationHistory=conversation_history,
        )
        ai_result = await service_client.call_ai_chat(ai_request)
        ai_response = ai_result.get("response") or ai_result.get("answer", "")

        ai_record = AIRecord(
            submissionId=submission.submissionId,
            studentId=submission.studentId,
            recordType="chat",
            studentQuery=query,
            aiResponse=ai_response,
            hintLevel=ai_result.get("hintLevel", 1),
            hint=ai_response,
            shouldShowCode=ai_result.get("shouldShowCode", False),
            referenceCode=ai_result.get("referenceCode", ""),
            rawResponse=json.dumps(ai_result),
        )
        session.add(ai_record)

        hint_log = HintUsageLog(
            studentId=submission.studentId,
            submissionId=submission.submissionId,
            aiRecordId=ai_record.id,
            hintLevel=ai_result.get("hintLevel", 1),
            hintType="chat",
        )
        session.add(hint_log)
        session.commit()

        return ai_result
