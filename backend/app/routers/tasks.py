"""任务/题目路由 — /api/tasks 和 /api/learning-tasks"""
import json
from fastapi import APIRouter, Depends, Query
from sqlmodel import Session, select, func
from database.connection import get_session
from database.models.task import Task, TestCase, LearningTask
from database.models.course import Course
from database.models.user import User
from app.schemas.common import success, error
from app.middleware.auth_middleware import get_current_user, get_teacher_user

router = APIRouter(prefix="/api/tasks", tags=["任务与题目"])


# ========== 题目 CRUD ==========

@router.get("")
def list_tasks(
    page: int = Query(1, ge=1),
    pageSize: int = Query(20, ge=1, le=100),
    courseId: int = Query(0, description="按课程筛选"),
    taskType: str = Query("", description="按任务类型筛选"),
    language: str = Query("", description="按语言筛选"),
    difficulty: str = Query("", description="按难度筛选"),
    session: Session = Depends(get_session),
):
    """获取题目列表"""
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

    result = []
    for task in tasks:
        result.append({
            "id": task.id,
            "courseId": task.courseId,
            "title": task.title,
            "description": task.description,
            "taskType": task.taskType,
            "language": task.language,
            "difficulty": task.difficulty,
            "knowledgePoints": task.knowledgePoints,
            "timeLimit": task.timeLimit,
            "memoryLimit": task.memoryLimit,
            "templateCode": task.templateCode,
            "createdAt": task.createdAt.strftime("%Y-%m-%dT%H:%M:%S"),
        })

    return success(data={
        "items": result,
        "total": total,
        "page": page,
        "pageSize": pageSize,
        "totalPages": (total + pageSize - 1) // pageSize,
    })


@router.get("/{task_id}")
def get_task(task_id: int, session: Session = Depends(get_session)):
    """获取题目详情（含测试用例信息，但对学生隐藏部分内容）"""
    task = session.get(Task, task_id)
    if not task:
        return error(404, "题目不存在")

    # 获取测试用例（对学生隐藏的用例不返回input/expectedOutput）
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

    return success(data={
        "id": task.id,
        "courseId": task.courseId,
        "title": task.title,
        "description": task.description,
        "taskType": task.taskType,
        "language": task.language,
        "difficulty": task.difficulty,
        "knowledgePoints": task.knowledgePoints,
        "timeLimit": task.timeLimit,
        "memoryLimit": task.memoryLimit,
        "templateCode": task.templateCode,
        "testCases": tc_list,
        "createdAt": task.createdAt.strftime("%Y-%m-%dT%H:%M:%S"),
    })


@router.post("")
def create_task(
    data: dict,
    current_user: User = Depends(get_teacher_user),
    session: Session = Depends(get_session),
):
    """教师创建题目（含测试用例）"""
    task = Task(
        courseId=data.get("courseId"),
        title=data.get("title"),
        description=data.get("description", ""),
        taskType=data.get("taskType"),
        language=data.get("language"),
        difficulty=data.get("difficulty", "basic"),
        knowledgePoints=json.dumps(data.get("knowledgePoints", [])),
        timeLimit=data.get("timeLimit", 2000),
        memoryLimit=data.get("memoryLimit", 128),
        templateCode=data.get("templateCode", ""),
    )
    session.add(task)
    session.commit()
    session.refresh(task)

    # 添加测试用例
    test_cases_data = data.get("testCases", [])
    for i, tc in enumerate(test_cases_data):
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


# ========== 学习任务 CRUD ==========

@router.get("/{task_id}/learning-tasks")
def list_learning_tasks(
    task_id: int,
    courseId: int = Query(0),
    session: Session = Depends(get_session),
):
    """获取某个题目下的学习任务"""
    query = select(LearningTask).where(LearningTask.taskId == task_id)
    if courseId:
        query = query.where(LearningTask.courseId == courseId)

    lts = session.exec(query).all()
    result = []
    for lt in lts:
        result.append({
            "id": lt.id,
            "taskId": lt.taskId,
            "courseId": lt.courseId,
            "title": lt.title,
            "description": lt.description,
            "startTime": lt.startTime.strftime("%Y-%m-%dT%H:%M:%S") if lt.startTime else None,
            "endTime": lt.endTime.strftime("%Y-%m-%dT%H:%M:%S") if lt.endTime else None,
            "maxAttempts": lt.maxAttempts,
            "isActive": lt.isActive,
        })

    return success(data=result)


@router.post("/{task_id}/learning-tasks")
def create_learning_task(
    task_id: int,
    data: dict,
    current_user: User = Depends(get_teacher_user),
    session: Session = Depends(get_session),
):
    """教师为题目创建学习任务"""
    task = session.get(Task, task_id)
    if not task:
        return error(404, "题目不存在")

    lt = LearningTask(
        taskId=task_id,
        courseId=data.get("courseId", task.courseId),
        title=data.get("title", task.title),
        description=data.get("description", ""),
        maxAttempts=data.get("maxAttempts", 10),
    )
    session.add(lt)
    session.commit()
    session.refresh(lt)
    return success(data={"id": lt.id, "title": lt.title}, message="学习任务创建成功")
