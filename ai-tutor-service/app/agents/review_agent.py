from app.schemas.common import TutorRequest
from app.schemas.review import ReviewData
from app.services.llm_service import LLMService


class ReviewAgent:
    def __init__(self, llm_service: LLMService | None = None) -> None:
        self.llm_service = llm_service or LLMService()

    async def run(self, request: TutorRequest) -> ReviewData:
        data = await self.llm_service.review(request)
        return ReviewData.model_validate(data)
