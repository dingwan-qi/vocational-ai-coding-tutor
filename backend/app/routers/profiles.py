"""画像与推荐路由 — /api/profiles, /api/recommendations（代理成员五）"""
from fastapi import APIRouter, Depends
from sqlmodel import Session
from database.connection import get_session
from database.models.user import User
from app.schemas.common import success, error
from app.middleware.auth_middleware import get_current_user
from app.services.client_service import service_client

router = APIRouter(tags=["画像与推荐"])


@router.get("/api/profiles/{student_id}")
async def get_profile(
    student_id: str,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """获取学生能力画像 — 代理成员五的接口"""
    # 学生只能看自己的画像
    if current_user.role == "student" and str(current_user.id) != student_id:
        return error(403, "无权查看其他学生的画像")

    result = await service_client.get_profile(student_id)
    if not result:
        return error(404, "画像数据不存在")

    return success(data=result)


@router.get("/api/recommendations/{student_id}")
async def get_recommendations(
    student_id: str,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """获取个性化推荐 — 代理成员五的接口"""
    if current_user.role == "student" and str(current_user.id) != student_id:
        return error(403, "无权查看其他学生的推荐")

    result = await service_client.get_recommendations(student_id)
    if not result:
        return error(404, "推荐数据不存在")

    return success(data=result)
