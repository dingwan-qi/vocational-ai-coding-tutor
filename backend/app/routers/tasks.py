"""Task and learning-task routes."""
import json

from fastapi import APIRouter, Depends, Query
from sqlmodel import Session, func, select

from app.middleware.auth_middleware import get_teacher_user
from app.schemas.common import error, success
from database.connection import get_session
from database.models.task import LearningTask, Task, TestCase
from database.models.user import User

router = APIRouter(prefix="/api/tasks", tags=["任务与题目"])

DEMO_TASK_ALIASES = {
    "task_loop_002": "计算 1 到 n 的整数和",
}


def _parse_knowledge_points(value: str):
    if not value:
        return []
    try:
        parsed = json.loads(value)
        return parsed if isinstance(parsed, list) else []
    except json.JSONDecodeError:
        return []


def _task_to_public(task: Task, test_case_count: int | None = None) -> dict:
    return {
        "id": task.id,
        "courseId": task.courseId,
        "title": task.title,
        "description": task.description,
        "taskType": task.taskType,
        "language": task.language,
        "difficulty": task.difficulty,
        "knowledgePoints": _parse_knowledge_points(task.knowledgePoints),
        "timeLimit": task.timeLimit,
        "memoryLimit": task.memoryLimit,
        "template": task.templateCode,
        "templateCode": task.templateCode,
        "testCaseCount": test_case_count if test_case_count is not None else len(task.testCases),
        "createdAt": task.createdAt.strftime("%Y-%m-%dT%H:%M:%S"),
    }


def _get_task_by_id_or_alias(session: Session, task_id: str) -> Task | None:
    if task_id.isdigit():
        return session.get(Task, int(task_id))

    title = DEMO_TASK_ALIASES.get(task_id)
    if title:
        return session.exec(select(Task).where(Task.title == title)).first()

    return None


@router.get("")
def list_tasks(
    page: int = Query(1, ge=1),
    pageSize: int = Query(20, ge=1, le=100),
    courseId: int = Query(0),
    taskType: str = Query(""),
    language: str = Query(""),
    difficulty: str = Query(""),
    session: Session = Depends(get_session),
):
    query = select(Task)
    if courseId:
        query = query.where(Task.courseId == courseId)
    if taskType:
        query = query.where(Task.taskType == taskType)
    if language:
        query = query.where(Task.language == language)
    if difficulty:
        query = query.where(Task.difficulty == difficulty)

    query = query.where(Task.isPublished == True)

    total = session.exec(select(func.count()).select_from(query.subquery())).one()
    tasks = session.exec(query.offset((page - 1) * pageSize).limit(pageSize)).all()

    return success(
        data={
            "items": [_task_to_public(task) for task in tasks],
            "total": total,
            "page": page,
            "pageSize": pageSize,
            "totalPages": (total + pageSize - 1) // pageSize,
        }
    )


@router.get("/{task_id}")
def get_task(task_id: str, session: Session = Depends(get_session)):
    task = _get_task_by_id_or_alias(session, task_id)
    if not task:
        return error(404, "题目不存在")

    test_cases = session.exec(
        select(TestCase).where(TestCase.taskId == task.id).order_by(TestCase.order)
    ).all()

    tc_list = []
    for tc in test_cases:
        tc_item = {
            "caseId": f"case_{tc.id}",
            "score": tc.score,
            "isHidden": tc.isHidden,
        }
        if not tc.isHidden:
            tc_item["input"] = tc.input
            tc_item["expectedOutput"] = tc.expectedOutput
        tc_list.append(tc_item)

    data = _task_to_public(task, test_case_count=len(test_cases))
    data["testCases"] = tc_list
    return success(data=data)


@router.post("")
def create_task(
    data: dict,
    current_user: User = Depends(get_teacher_user),
    session: Session = Depends(get_session),
):
    task = Task(
        courseId=data.get("courseId"),
        title=data.get("title"),
        description=data.get("description", ""),
        taskType=data.get("taskType"),
        language=data.get("language"),
        difficulty=data.get("difficulty", "basic"),
        knowledgePoints=json.dumps(data.get("knowledgePoints", []), ensure_ascii=False),
        timeLimit=data.get("timeLimit", 2000),
        memoryLimit=data.get("memoryLimit", 128),
        templateCode=data.get("templateCode", ""),
        isPublished=data.get("isPublished", True),
    )
    session.add(task)
    session.commit()
    session.refresh(task)

    for i, tc in enumerate(data.get("testCases", [])):
        test_case = TestCase(
            taskId=task.id,
            input=tc.get("input", ""),
            expectedOutput=tc.get("expectedOutput", ""),
            isHidden=tc.get("isHidden", False),
            score=tc.get("score", 10),
            order=i,
        )
        session.add(test_case)

    session.commit()
    return success(data={"id": task.id, "title": task.title}, message="题目创建成功")


@router.get("/{task_id}/learning-tasks")
def list_learning_tasks(
    task_id: int,
    courseId: int = Query(0),
    session: Session = Depends(get_session),
):
    query = select(LearningTask).where(LearningTask.taskId == task_id)
    if courseId:
        query = query.where(LearningTask.courseId == courseId)

    learning_tasks = session.exec(query).all()
    result = []
    for lt in learning_tasks:
        result.append(
            {
                "id": lt.id,
                "taskId": lt.taskId,
                "courseId": lt.courseId,
                "title": lt.title,
                "description": lt.description,
                "startTime": lt.startTime.strftime("%Y-%m-%dT%H:%M:%S")
                if lt.startTime
                else None,
                "endTime": lt.endTime.strftime("%Y-%m-%dT%H:%M:%S")
                if lt.endTime
                else None,
                "maxAttempts": lt.maxAttempts,
                "isActive": lt.isActive,
            }
        )

    return success(data=result)


@router.post("/{task_id}/learning-tasks")
def create_learning_task(
    task_id: int,
    data: dict,
    current_user: User = Depends(get_teacher_user),
    session: Session = Depends(get_session),
):
    task = session.get(Task, task_id)
    if not task:
        return error(404, "题目不存在")

    learning_task = LearningTask(
        taskId=task_id,
        courseId=data.get("courseId", task.courseId),
        title=data.get("title", task.title),
        description=data.get("description", ""),
        maxAttempts=data.get("maxAttempts", 10),
    )
    session.add(learning_task)
    session.commit()
    session.refresh(learning_task)
    return success(data={"id": learning_task.id, "title": learning_task.title}, message="学习任务创建成功")
