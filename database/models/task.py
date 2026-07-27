"""题目/任务、学习任务和测试用例模型"""
from datetime import datetime
from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship, Column, JSON


class TaskBase(SQLModel):
    courseId: int = Field(foreign_key="courses.id", index=True)
    title: str = Field(max_length=300)
    description: str = Field(max_length=5000, default="")
    taskType: str = Field(max_length=30, index=True)  # algorithm / database / frontend / backend / project
    language: str = Field(max_length=30)  # python / java / sql / html-css-js / fastapi / springboot
    difficulty: str = Field(max_length=20, default="basic")  # basic / practice / advanced
    knowledgePoints: str = Field(max_length=2000, default="")  # JSON字符串，关联知识点ID列表
    timeLimit: int = Field(default=2000)  # ms
    memoryLimit: int = Field(default=128)  # MB
    templateCode: str = Field(max_length=10000, default="")  # 代码模板
    isPublished: bool = Field(default=False)


class Task(TaskBase, table=True):
    __tablename__ = "tasks"

    id: Optional[int] = Field(default=None, primary_key=True)
    createdAt: datetime = Field(default_factory=datetime.now)
    updatedAt: datetime = Field(default_factory=datetime.now)

    course: "Course" = Relationship(back_populates="tasks")
    testCases: List["TestCase"] = Relationship(back_populates="task")
    learningTasks: List["LearningTask"] = Relationship(back_populates="task")


class TestCase(SQLModel, table=True):
    __tablename__ = "test_cases"

    id: Optional[int] = Field(default=None, primary_key=True)
    taskId: int = Field(foreign_key="tasks.id", index=True)
    input: str = Field(max_length=5000, default="")
    expectedOutput: str = Field(max_length=5000, default="")
    isHidden: bool = Field(default=False)  # 对学生隐藏
    score: int = Field(default=10)  # 该用例分值，单题所有用例总分应为100
    order: int = Field(default=0)

    task: Task = Relationship(back_populates="testCases")


class LearningTask(SQLModel, table=True):
    __tablename__ = "learning_tasks"

    id: Optional[int] = Field(default=None, primary_key=True)
    taskId: int = Field(foreign_key="tasks.id", index=True)
    courseId: int = Field(foreign_key="courses.id", index=True)
    title: str = Field(max_length=300)
    description: str = Field(max_length=2000, default="")
    startTime: Optional[datetime] = Field(default=None)
    endTime: Optional[datetime] = Field(default=None)
    maxAttempts: int = Field(default=10)
    isActive: bool = Field(default=True)
    createdAt: datetime = Field(default_factory=datetime.now)

    task: Task = Relationship(back_populates="learningTasks")
    course: "Course" = Relationship(back_populates="learningTasks")
    submissions: List["Submission"] = Relationship(back_populates="learningTask")
