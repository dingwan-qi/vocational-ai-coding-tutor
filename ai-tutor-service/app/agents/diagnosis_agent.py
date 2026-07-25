from app.schemas.common import TutorRequest
from app.schemas.diagnose import DiagnosisData
from app.services.llm_service import LLMService


class DiagnosisAgent:
    def __init__(self, llm_service: LLMService | None = None) -> None:
        self.llm_service = llm_service or LLMService()

    async def run(self, request: TutorRequest) -> DiagnosisData:
        data = await self.llm_service.diagnose(request)
        return DiagnosisData.model_validate(data)
