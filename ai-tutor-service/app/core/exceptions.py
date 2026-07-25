from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.schemas.common import error_response


class TutorServiceError(Exception):
    def __init__(self, message: str, status_code: int = 400) -> None:
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class LLMServiceUnavailable(TutorServiceError):
    def __init__(self, message: str = "大模型服务不可用") -> None:
        super().__init__(message, status_code=503)


async def tutor_service_exception_handler(
    request: Request, exc: TutorServiceError
) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response(exc.status_code, exc.message),
    )


async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content=error_response(422, "数据校验失败"),
    )


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=500,
        content=error_response(500, "服务内部错误"),
    )


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(TutorServiceError, tutor_service_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)
