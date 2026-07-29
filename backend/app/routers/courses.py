"""Course routes."""
from fastapi import APIRouter, Depends, Query
from sqlmodel import Session, func, select

from app.middleware.auth_middleware import get_current_user, get_teacher_user
from app.schemas.common import error, success
from database.connection import get_session
from database.models.course import Course, CourseCreate, Enrollment
from database.models.task import Task
from database.models.user import User

router = APIRouter(prefix="/api/courses", tags=["课程"])


def _course_to_public(session: Session, course: Course) -> dict:
    tasks = session.exec(select(Task).where(Task.courseId == course.id)).all()
    task_types = sorted({task.taskType for task in tasks}) or ["algorithm"]
    student_count = session.exec(
        select(func.count()).where(Enrollment.courseId == course.id)
    ).one()
    teacher = session.get(User, course.teacherId)

    return {
        "id": str(course.id),
        "name": course.courseName,
        "courseName": course.courseName,
        "description": course.description,
        "coverImage": course.coverImage,
        "taskTypes": task_types,
        "taskCount": len(tasks),
        "completedCount": 0,
        "progress": 0,
        "teacherId": course.teacherId,
        "teacherName": teacher.realName if teacher else "",
        "isPublished": course.isPublished,
        "studentCount": student_count,
        "createdAt": course.createdAt.strftime("%Y-%m-%dT%H:%M:%S"),
    }


@router.get("")
def list_courses(
    page: int = Query(1, ge=1),
    pageSize: int = Query(20, ge=1, le=100),
    role: str = Query(""),
    taskType: str = Query(""),
    keyword: str = Query(""),
    session: Session = Depends(get_session),
):
    query = select(Course)
    if role:
        query = query.join(User, Course.teacherId == User.id).where(User.role == role)
    if keyword:
        query = query.where(Course.courseName.contains(keyword))

    total = session.exec(select(func.count()).select_from(query.subquery())).one()
    courses = session.exec(query.offset((page - 1) * pageSize).limit(pageSize)).all()
    items = [_course_to_public(session, course) for course in courses]
    if taskType:
        items = [course for course in items if taskType in course["taskTypes"]]
        total = len(items)

    return success(
        data={
            "items": items,
            "total": total,
            "page": page,
            "pageSize": pageSize,
            "totalPages": (total + pageSize - 1) // pageSize if total else 0,
        }
    )


@router.post("")
def create_course(
    data: CourseCreate,
    current_user: User = Depends(get_teacher_user),
    session: Session = Depends(get_session),
):
    course = Course(
        courseName=data.courseName,
        description=data.description,
        coverImage=data.coverImage,
        teacherId=current_user.id,
        isPublished=True,
    )
    session.add(course)
    session.commit()
    session.refresh(course)
    return success(data=_course_to_public(session, course), message="课程创建成功")


@router.get("/{course_id}")
def get_course(course_id: int, session: Session = Depends(get_session)):
    course = session.get(Course, course_id)
    if not course:
        return error(404, "课程不存在")
    return success(data=_course_to_public(session, course))


@router.post("/{course_id}/students")
def enroll_student(
    course_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    course = session.get(Course, course_id)
    if not course:
        return error(404, "课程不存在")

    existing = session.exec(
        select(Enrollment).where(
            Enrollment.courseId == course_id,
            Enrollment.studentId == current_user.id,
        )
    ).first()
    if existing:
        return error(400, "已加入该课程")

    session.add(Enrollment(courseId=course_id, studentId=current_user.id))
    session.commit()
    return success(message="加入课程成功")


@router.get("/{course_id}/students")
def list_course_students(
    course_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    course = session.get(Course, course_id)
    if not course:
        return error(404, "课程不存在")

    enrollments = session.exec(
        select(Enrollment).where(Enrollment.courseId == course_id)
    ).all()

    students = []
    for enrollment in enrollments:
        student = session.get(User, enrollment.studentId)
        if student:
            students.append(
                {
                    "id": student.id,
                    "username": student.username,
                    "realName": student.realName,
                    "email": student.email,
                    "enrolledAt": enrollment.enrolledAt.strftime("%Y-%m-%dT%H:%M:%S"),
                }
            )

    return success(data=students)
