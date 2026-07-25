from app.schemas.common import TutorRequest
from app.schemas.hint import HintData
from app.services.llm_service import LLMService


class HintAgent:
    def __init__(self, llm_service: LLMService | None = None) -> None:
        self.llm_service = llm_service or LLMService()

    async def run(self, request: TutorRequest) -> HintData:
        data = await self.llm_service.hint(request)
        return HintData.model_validate(data)
