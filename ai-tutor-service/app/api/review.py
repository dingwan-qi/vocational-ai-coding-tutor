from fastapi import APIRouter

from app.agents.review_agent import ReviewAgent
from app.schemas.common import TutorRequest, success_response

router = APIRouter(prefix="/api/ai", tags=["学习复盘"])


@router.post("/review")
async def review(request: TutorRequest) -> dict:
    result = await ReviewAgent().run(request)
    return success_response(result.model_dump(by_alias=True, exclude_none=True))
