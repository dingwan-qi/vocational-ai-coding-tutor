"""知识点路由 — /api/knowledge-points"""
from fastapi import APIRouter, Depends, Query
from sqlmodel import Session, select, func
from database.connection import get_session
from database.models.knowledge_point import KnowledgePoint
from app.schemas.common import success, error

router = APIRouter(prefix="/api/knowledge-points", tags=["知识点"])


@router.get("")
def list_knowledge_points(
    page: int = Query(1, ge=1),
    pageSize: int = Query(100, ge=1, le=500),
    domain: str = Query("", description="按领域筛选: common/python/java/sql/backend/frontend"),
    learningStage: str = Query("", description="按学习阶段筛选"),
    enabled: bool = Query(True, description="是否只查启用状态"),
    session: Session = Depends(get_session),
):
    """获取知识点列表（支持大数据量，默认每页100条）"""
    query = select(KnowledgePoint)
    if domain:
        query = query.where(KnowledgePoint.domain == domain)
    if learningStage:
        query = query.where(KnowledgePoint.learningStage == learningStage)
    if enabled:
        query = query.where(KnowledgePoint.enabled == True)

    # 按displayOrder排序
    query = query.order_by(KnowledgePoint.domain, KnowledgePoint.displayOrder)

    total = session.exec(select(func.count()).select_from(query.subquery())).one()
    items = session.exec(query.offset((page - 1) * pageSize).limit(pageSize)).all()

    result = []
    for kp in items:
        result.append({
            "id": kp.id,
            "knowledgePointId": kp.knowledgePointId,
            "knowledgePointName": kp.knowledgePointName,
            "domain": kp.domain,
            "module": kp.module,
            "learningStage": kp.learningStage,
            "description": kp.description,
            "prerequisites": kp.prerequisites,
            "learningObjectives": kp.learningObjectives,
            "commonErrors": kp.commonErrors,
            "relatedErrorTypes": kp.relatedErrorTypes,
            "taskTypes": kp.taskTypes,
            "languages": kp.languages,
            "phase": kp.phase,
            "enabled": kp.enabled,
            "displayOrder": kp.displayOrder,
        })

    return success(data={
        "items": result,
        "total": total,
        "page": page,
        "pageSize": pageSize,
        "totalPages": (total + pageSize - 1) // pageSize,
    })


@router.get("/domains")
def list_domains(session: Session = Depends(get_session)):
    """获取所有知识点领域统计"""
    stmt = select(
        KnowledgePoint.domain,
        func.count().label("count"),
    ).where(KnowledgePoint.enabled == True).group_by(KnowledgePoint.domain)

    results = session.exec(stmt).all()
    domains = [{"domain": r[0], "count": r[1]} for r in results]

    return success(data=domains)
