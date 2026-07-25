from fastapi import APIRouter

from app.agents.hint_agent import HintAgent
from app.schemas.common import TutorRequest, success_response

router = APIRouter(prefix="/api/ai", tags=["AI提示"])


@router.post("/hint")
async def hint(request: TutorRequest) -> dict:
    result = await HintAgent().run(request)
    return success_response(result.model_dump(by_alias=True, exclude_none=True))
