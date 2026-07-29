"""用户模型 — 学生和教师"""
from datetime import datetime
from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship


class UserBase(SQLModel):
    username: str = Field(max_length=50, unique=True, index=True)
    email: str = Field(max_length=120)
    role: str = Field(max_length=20, default="student")  # student / teacher
    realName: str = Field(max_length=50, default="")


class User(UserBase, table=True):
    __tablename__ = "users"

    id: Optional[int] = Field(default=None, primary_key=True)
    hashedPassword: str = Field(max_length=255)
    isActive: bool = Field(default=True)
    createdAt: datetime = Field(default_factory=datetime.now)
    updatedAt: datetime = Field(default_factory=datetime.now)

    # 关系
    enrollments: List["Enrollment"] = Relationship(back_populates="student")
    submissions: List["Submission"] = Relationship(back_populates="student")


class UserCreate(SQLModel):
    username: str
    email: str
    password: str
    role: str = "student"
    realName: str = ""


class UserLogin(SQLModel):
    username: str
    password: str


class UserPublic(SQLModel):
    id: int
    username: str
    email: str
    role: str
    realName: str
    isActive: bool
    createdAt: datetime


class TokenResponse(SQLModel):
    accessToken: str
    tokenType: str = "bearer"
    user: UserPublic
