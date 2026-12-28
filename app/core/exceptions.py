import logging

from fastapi import Request, status
from fastapi.responses import JSONResponse

from app.core.logging import request_id_var

logger = logging.getLogger("app.error")


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    request_id = getattr(request.state, "request_id", "-")
    token = request_id_var.set(request_id)

    try:
        logger.error(
            "unhandled application exception",
            exc_info=(type(exc), exc, exc.__traceback__),
            extra={
                "extra_data": {
                    "method": request.method,
                    "path": request.url.path,
                    "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
                }
            },
        )
    finally:
        request_id_var.reset(token)

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "code": status.HTTP_500_INTERNAL_SERVER_ERROR,
            "message": "Internal server error",
            "data": None,
        },
        headers={"X-Request-ID": request_id},
    )
