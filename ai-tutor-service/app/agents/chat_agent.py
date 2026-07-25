from app.schemas.chat import ChatData
from app.schemas.common import TutorRequest
from app.services.llm_service import LLMService


class ChatAgent:
    def __init__(self, llm_service: LLMService | None = None) -> None:
        self.llm_service = llm_service or LLMService()

    async def run(self, request: TutorRequest) -> ChatData:
        data = await self.llm_service.chat(request)
        return ChatData.model_validate(data)
