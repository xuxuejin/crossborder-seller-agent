import logging
from contextlib import contextmanager
from typing import Any, cast

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.types import ExceptionHandler

from app.core.logging import request_id_var

logger = logging.getLogger("app.error")


@contextmanager
def _bind_request_id(request: Request):
    request_id = getattr(request.state, "request_id", "-")
    token = request_id_var.set(request_id)
    try:
        yield request_id
    finally:
        request_id_var.reset(token)


def _error_response(
    request_id: str, *, status_code: int, code: int, message: str, data: Any = None
):
    return JSONResponse(
        status_code=status_code,
        content={"code": code, "message": message, "data": data},
        headers={"X-Request-ID": request_id},
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    errors = [
        {
            "field": ".".join(str(loc) for loc in err["loc"] if loc != "body"),
            "message": err["msg"],
            "type": err["type"],
        }
        for err in exc.errors()
    ]

    with _bind_request_id(request) as request_id:
        logger.warning(
            "request validation error",
            extra={
                "extra_data": {
                    "method": request.method,
                    "path": request.url.path,
                    "status_code": status.HTTP_422_UNPROCESSABLE_ENTITY,
                    "errors": errors,
                }
            },
        )
        return _error_response(
            request_id,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            code=42200,
            message="请求参数校验失败",
            data=errors,
        )


async def http_exception_handler(
    request: Request,
    exc: HTTPException | StarletteHTTPException,
) -> JSONResponse:
    message = exc.detail if isinstance(exc.detail, str) and exc.detail else "请求失败"

    with _bind_request_id(request) as request_id:
        logger.warning(
            "http exception",
            extra={
                "extra_data": {
                    "method": request.method,
                    "path": request.url.path,
                    "status_code": exc.status_code,
                    "detail": exc.detail,
                }
            },
        )
        return _error_response(
            request_id,
            status_code=exc.status_code,
            code=exc.status_code,
            message=message,
            data=None if isinstance(exc.detail, str) else exc.detail,
        )


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    with _bind_request_id(request) as request_id:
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
        return _error_response(
            request_id,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            message="Internal server error",
            data=None,
        )


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(
        RequestValidationError, cast(ExceptionHandler, validation_exception_handler)
    )
    app.add_exception_handler(
        HTTPException, cast(ExceptionHandler, http_exception_handler)
    )
    app.add_exception_handler(
        StarletteHTTPException, cast(ExceptionHandler, http_exception_handler)
    )
    app.add_exception_handler(Exception, unhandled_exception_handler)
