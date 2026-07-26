"""课程和选课模型"""
from datetime import datetime
from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship


class CourseBase(SQLModel):
    courseName: str = Field(max_length=200)
    description: str = Field(default="", max_length=2000)
    teacherId: int = Field(foreign_key="users.id")
    coverImage: str = Field(default="", max_length=500)
    isPublished: bool = Field(default=False)


class Course(CourseBase, table=True):
    __tablename__ = "courses"

    id: Optional[int] = Field(default=None, primary_key=True)
    createdAt: datetime = Field(default_factory=datetime.now)
    updatedAt: datetime = Field(default_factory=datetime.now)

    enrollments: List["Enrollment"] = Relationship(back_populates="course")
    tasks: List["Task"] = Relationship(back_populates="course")
    learningTasks: List["LearningTask"] = Relationship(back_populates="course")


class CourseCreate(SQLModel):
    courseName: str
    description: str = ""
    coverImage: str = ""


class CoursePublic(SQLModel):
    id: int
    courseName: str
    description: str
    teacherId: int
    coverImage: str
    isPublished: bool
    studentCount: int = 0
    createdAt: datetime


class Enrollment(SQLModel, table=True):
    __tablename__ = "enrollments"

    id: Optional[int] = Field(default=None, primary_key=True)
    courseId: int = Field(foreign_key="courses.id", index=True)
    studentId: int = Field(foreign_key="users.id", index=True)
    enrolledAt: datetime = Field(default_factory=datetime.now)

    course: Course = Relationship(back_populates="enrollments")
    student: "User" = Relationship(back_populates="enrollments")
