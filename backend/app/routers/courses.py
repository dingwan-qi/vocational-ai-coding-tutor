"""课程路由 — /api/courses"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select, func
from database.connection import get_session
from database.models.course import Course, CourseCreate, CoursePublic, Enrollment
from database.models.user import User
from app.schemas.common import success, error
from app.middleware.auth_middleware import get_current_user, get_teacher_user

router = APIRouter(prefix="/api/courses", tags=["课程"])


@router.get("")
def list_courses(
    page: int = Query(1, ge=1),
    pageSize: int = Query(20, ge=1, le=100),
    role: str = Query("", description="student / teacher 筛选"),
    session: Session = Depends(get_session),
):
    """获取课程列表（支持分页和角色筛选）"""
    query = select(Course)
    if role:
        # 按教师角色筛选（通过关联用户表）
        query = query.join(User, Course.teacherId == User.id).where(User.role == role)

    total = session.exec(select(func.count()).select_from(query.subquery())).one()
    courses = session.exec(query.offset((page - 1) * pageSize).limit(pageSize)).all()

    # 统计每个课程的学生数
    result = []
    for course in courses:
        student_count = session.exec(
            select(func.count()).where(Enrollment.courseId == course.id)
        ).one()
        teacher = session.get(User, course.teacherId)
        result.append({
            "id": course.id,
            "courseName": course.courseName,
            "description": course.description,
            "teacherId": course.teacherId,
            "teacherName": teacher.realName if teacher else "",
            "coverImage": course.coverImage,
            "isPublished": course.isPublished,
            "studentCount": student_count,
            "createdAt": course.createdAt.strftime("%Y-%m-%dT%H:%M:%S"),
        })

    return success(data={
        "items": result,
        "total": total,
        "page": page,
        "pageSize": pageSize,
        "totalPages": (total + pageSize - 1) // pageSize,
    })


@router.post("")
def create_course(
    data: CourseCreate,
    current_user: User = Depends(get_teacher_user),
    session: Session = Depends(get_session),
):
    """教师创建课程"""
    course = Course(
        courseName=data.courseName,
        description=data.description,
        coverImage=data.coverImage,
        teacherId=current_user.id,
    )
    session.add(course)
    session.commit()
    session.refresh(course)
    return success(data={
        "id": course.id,
        "courseName": course.courseName,
        "description": course.description,
        "teacherId": course.teacherId,
        "coverImage": course.coverImage,
        "isPublished": course.isPublished,
    }, message="课程创建成功")


@router.get("/{course_id}")
def get_course(course_id: int, session: Session = Depends(get_session)):
    """获取课程详情"""
    course = session.get(Course, course_id)
    if not course:
        return error(404, "课程不存在")

    teacher = session.get(User, course.teacherId)
    student_count = session.exec(
        select(func.count()).where(Enrollment.courseId == course.id)
    ).one()

    return success(data={
        "id": course.id,
        "courseName": course.courseName,
        "description": course.description,
        "teacherId": course.teacherId,
        "teacherName": teacher.realName if teacher else "",
        "coverImage": course.coverImage,
        "isPublished": course.isPublished,
        "studentCount": student_count,
        "createdAt": course.createdAt.strftime("%Y-%m-%dT%H:%M:%S"),
    })


@router.post("/{course_id}/students")
def enroll_student(
    course_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """学生加入课程"""
    course = session.get(Course, course_id)
    if not course:
        return error(404, "课程不存在")

    # 检查是否已加入
    existing = session.exec(
        select(Enrollment).where(
            Enrollment.courseId == course_id,
            Enrollment.studentId == current_user.id,
        )
    ).first()
    if existing:
        return error(400, "已加入该课程")

    enrollment = Enrollment(courseId=course_id, studentId=current_user.id)
    session.add(enrollment)
    session.commit()
    return success(message="加入课程成功")


@router.get("/{course_id}/students")
def list_course_students(
    course_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """获取课程学生列表"""
    course = session.get(Course, course_id)
    if not course:
        return error(404, "课程不存在")

    enrollments = session.exec(
        select(Enrollment).where(Enrollment.courseId == course_id)
    ).all()

    students = []
    for enr in enrollments:
        student = session.get(User, enr.studentId)
        if student:
            students.append({
                "id": student.id,
                "username": student.username,
                "realName": student.realName,
                "email": student.email,
                "enrolledAt": enr.enrolledAt.strftime("%Y-%m-%dT%H:%M:%S"),
            })

    return success(data=students)
