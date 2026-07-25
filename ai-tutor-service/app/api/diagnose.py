from fastapi import APIRouter

from app.agents.diagnosis_agent import DiagnosisAgent
from app.schemas.common import TutorRequest, success_response

router = APIRouter(prefix="/api/ai", tags=["AI诊断"])


@router.post("/diagnose")
async def diagnose(request: TutorRequest) -> dict:
    result = await DiagnosisAgent().run(request)
    return success_response(result.model_dump(by_alias=True, exclude_none=True))
