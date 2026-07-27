"""认证路由 — POST /api/auth/register, POST /api/auth/login"""
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session
from database.connection import get_session
from database.models.user import UserCreate, UserLogin, UserPublic, TokenResponse
from app.schemas.common import success, error
from app.services.auth_service import (
    register_user, authenticate_user, create_access_token, get_user_by_username,
)
from app.middleware.auth_middleware import get_current_user
from database.models.user import User

router = APIRouter(prefix="/api/auth", tags=["认证"])


@router.post("/register")
def register(data: UserCreate, session: Session = Depends(get_session)):
    """学生/教师注册"""
    # 检查用户名是否已存在
    existing = get_user_by_username(session, data.username)
    if existing:
        return error(400, "用户名已存在")

    if data.role not in ["student", "teacher"]:
        return error(400, "角色必须是 student 或 teacher")

    try:
        user = register_user(
            session,
            username=data.username,
            email=data.email,
            password=data.password,
            role=data.role,
            realName=data.realName,
        )
        user_public = UserPublic(
            id=user.id,
            username=user.username,
            email=user.email,
            role=user.role,
            realName=user.realName,
            isActive=user.isActive,
            createdAt=user.createdAt,
        )
        return success(data=user_public.model_dump(), message="注册成功")
    except Exception as e:
        return error(500, f"注册失败: {str(e)}")


@router.post("/login")
def login(data: UserLogin, session: Session = Depends(get_session)):
    """用户登录，返回JWT Token"""
    user = authenticate_user(session, data.username, data.password)
    if not user:
        return error(401, "用户名或密码错误")

    access_token = create_access_token(data={"sub": str(user.id), "role": user.role})
    user_public = UserPublic(
        id=user.id,
        username=user.username,
        email=user.email,
        role=user.role,
        realName=user.realName,
        isActive=user.isActive,
        createdAt=user.createdAt,
    )
    token_response = TokenResponse(
        accessToken=access_token,
        tokenType="bearer",
        user=user_public,
    )
    return success(data=token_response.model_dump(), message="登录成功")


@router.get("/me")
def get_me(current_user: User = Depends(get_current_user)):
    """获取当前登录用户信息"""
    user_public = UserPublic(
        id=current_user.id,
        username=current_user.username,
        email=current_user.email,
        role=current_user.role,
        realName=current_user.realName,
        isActive=current_user.isActive,
        createdAt=current_user.createdAt,
    )
    return success(data=user_public.model_dump())
