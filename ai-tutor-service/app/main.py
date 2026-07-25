from fastapi import FastAPI

from app.api import chat, diagnose, hint, review
from app.core.config import get_settings
from app.core.exceptions import register_exception_handlers
from app.core.logging_config import configure_logging
from app.schemas.common import success_response

configure_logging()

app = FastAPI(
    title="ai-tutor-service",
    description="面向职业教育的个性化AI助教模块",
    version="0.1.0",
)
register_exception_handlers(app)

app.include_router(diagnose.router)
app.include_router(hint.router)
app.include_router(chat.router)
app.include_router(review.router)


@app.get("/health", tags=["健康检查"])
async def health() -> dict:
    settings = get_settings()
    return success_response(
        {
            "service": "ai-tutor-service",
            "status": "UP",
            "llmMode": settings.effective_llm_mode,
        }
    )
