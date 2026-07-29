"""Local demo data for the integrated video environment."""
from sqlmodel import Session, select, func

from app.services.auth_service import hash_password
from database.connection import engine
from database.models.course import Course
from database.models.task import Task, TestCase
from database.models.user import User


def seed_demo_data() -> None:
    """Create one published course and task when the local database is empty."""
    with Session(engine) as session:
        task_count = session.exec(select(func.count()).select_from(Task)).one()
        if task_count:
            return

        teacher = session.exec(
            select(User).where(User.username == "demo_teacher")
        ).first()
        if not teacher:
            teacher = User(
                username="demo_teacher",
                email="teacher@example.com",
                hashedPassword=hash_password("123456"),
                role="teacher",
                realName="演示教师",
            )
            session.add(teacher)
            session.commit()
            session.refresh(teacher)

        course = Course(
            courseName="Python 程序设计基础",
            description="面向职业教育的编程基础演示课程",
            teacherId=teacher.id,
            isPublished=True,
        )
        session.add(course)
        session.commit()
        session.refresh(course)

        task = Task(
            courseId=course.id,
            title="计算 1 到 n 的整数和",
            description=(
                "输入一个正整数 n，输出 1 到 n 所有整数的和。\n\n"
                "要求使用循环完成累加，注意循环边界需要包含 n。"
            ),
            taskType="algorithm",
            language="python",
            difficulty="basic",
            knowledgePoints=(
                '[{"knowledgePointId":"loop_boundary",'
                '"knowledgePointName":"循环边界"}]'
            ),
            timeLimit=2000,
            memoryLimit=128,
            templateCode=(
                "def solution():\n"
                "    n = int(input().strip())\n"
                "    total = 0\n"
                "    # TODO: 补全循环边界\n"
                "    print(total)\n\n"
                "if __name__ == \"__main__\":\n"
                "    solution()\n"
            ),
            isPublished=True,
        )
        session.add(task)
        session.commit()
        session.refresh(task)

        test_cases = [
            TestCase(
                taskId=task.id,
                input="10",
                expectedOutput="55",
                score=40,
                isHidden=False,
                order=1,
            ),
            TestCase(
                taskId=task.id,
                input="100",
                expectedOutput="5050",
                score=60,
                isHidden=True,
                order=2,
            ),
        ]
        session.add_all(test_cases)
        session.commit()
