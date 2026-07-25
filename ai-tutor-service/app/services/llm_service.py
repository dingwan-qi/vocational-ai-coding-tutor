from typing import Any

import httpx

from app.core.config import get_settings
from app.core.exceptions import LLMServiceUnavailable
from app.schemas.common import TutorRequest
from app.services.mock_llm_service import MockLLMService
from app.services.prompt_service import PromptService
from app.services.response_parser import (
    enforce_chat_safety,
    enforce_hint_safety,
    parse_json_object,
)


class LLMService:
    def __init__(self) -> None:
        self.prompt_service = PromptService()
        self.mock_service = MockLLMService()

    async def diagnose(self, request: TutorRequest) -> dict[str, Any]:
        return await self._complete("diagnose", request)

    async def hint(self, request: TutorRequest) -> dict[str, Any]:
        data = await self._complete("hint", request)
        return enforce_hint_safety(data, request.student_profile.current_hint_level)

    async def chat(self, request: TutorRequest) -> dict[str, Any]:
        data = await self._complete("chat", request)
        return enforce_chat_safety(data, request.student_profile.current_hint_level)

    async def review(self, request: TutorRequest) -> dict[str, Any]:
        return await self._complete("review", request)

    async def _complete(self, action: str, request: TutorRequest) -> dict[str, Any]:
        settings = get_settings()
        if settings.effective_llm_mode == "mock":
            return await getattr(self.mock_service, action)(request)

        prompt = self.prompt_service.build_prompt(request.task.task_type, action)
        payload = {
            "model": settings.llm_model,
            "temperature": settings.llm_temperature,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": prompt},
                {
                    "role": "user",
                    "content": request.model_dump_json(by_alias=True, exclude_none=True),
                },
            ],
        }
        base_url = settings.llm_base_url or "https://api.openai.com/v1"
        try:
            async with httpx.AsyncClient(timeout=20) as client:
                response = await client.post(
                    f"{base_url}/chat/completions",
                    json=payload,
                    headers={"Authorization": f"Bearer {settings.llm_api_key}"},
                )
                response.raise_for_status()
                body = response.json()
                content = body["choices"][0]["message"]["content"]
        except Exception as exc:
            raise LLMServiceUnavailable() from exc

        fallback = await getattr(self.mock_service, action)(request)
        return parse_json_object(content, fallback)
