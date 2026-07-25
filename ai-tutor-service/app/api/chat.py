from fastapi import APIRouter

from app.agents.chat_agent import ChatAgent
from app.schemas.common import TutorRequest, success_response

router = APIRouter(prefix="/api/ai", tags=["AI追问"])


@router.post("/chat")
async def chat(request: TutorRequest) -> dict:
    result = await ChatAgent().run(request)
    return success_response(result.model_dump(by_alias=True, exclude_none=True))
