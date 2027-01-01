import logging
from collections.abc import Mapping
from contextlib import contextmanager
from typing import Any, cast

from fastapi import FastAPI, Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.types import ExceptionHandler

from app.core.logging import request_id_var
from app.core.response_codes import BizCode
from app.exceptions.base import AppError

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
    request_id: str,
    *,
    status_code: int,
    code: int,
    message: str,
    data: Any = None,
    headers: Mapping[str, str] | None = None,
) -> JSONResponse:
    response_headers = {
        "X-Request-ID": request_id,
        **(headers or {}),
    }

    return JSONResponse(
        status_code=status_code,
        content=jsonable_encoder(
            {
                "code": code,
                "message": message,
                "data": data,
            }
        ),
        headers=response_headers,
    )


# 业务异常处理
async def app_exception_handler(
    request: Request,
    exc: AppError,
) -> JSONResponse:
    with _bind_request_id(request) as request_id:
        logger.warning(
            "application error",
            extra={
                "extra_data": {
                    "method": request.method,
                    "path": request.url.path,
                    "status_code": exc.status_code,
                    "code": exc.code,
                    "error": type(exc).__name__,
                }
            },
        )

        return _error_response(
            request_id,
            status_code=exc.status_code,
            code=exc.code,
            message=exc.message,
            data=exc.data,
        )


# 请求参数校验异常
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
                    "errors": errors,
                }
            },
        )

        return _error_response(
            request_id,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            code=BizCode.INVALID_PARAMS,
            message="请求参数校验失败",
            data=errors,
        )


# HTTP 异常处理
HTTP_BIZ_CODE_MAP = {
    status.HTTP_400_BAD_REQUEST: BizCode.INVALID_PARAMS,
    status.HTTP_401_UNAUTHORIZED: BizCode.TOKEN_INVALID,
    status.HTTP_403_FORBIDDEN: BizCode.PERMISSION_DENIED,
    status.HTTP_404_NOT_FOUND: BizCode.RESOURCE_NOT_FOUND
    if hasattr(BizCode, "RESOURCE_NOT_FOUND")
    else BizCode.INVALID_PARAMS,
    status.HTTP_405_METHOD_NOT_ALLOWED: BizCode.INVALID_PARAMS,
    status.HTTP_409_CONFLICT: BizCode.RESOURCE_CONFLICT
    if hasattr(BizCode, "RESOURCE_CONFLICT")
    else BizCode.INVALID_PARAMS,
    status.HTTP_422_UNPROCESSABLE_ENTITY: BizCode.INVALID_PARAMS,
    status.HTTP_429_TOO_MANY_REQUESTS: BizCode.REQUEST_TOO_FREQUENT,
}


async def http_exception_handler(
    request: Request,
    exc: StarletteHTTPException,
) -> JSONResponse:
    message = exc.detail if isinstance(exc.detail, str) and exc.detail else "请求失败"

    code = HTTP_BIZ_CODE_MAP.get(
        exc.status_code,
        BizCode.INTERNAL_ERROR if exc.status_code >= 500 else BizCode.INVALID_PARAMS,
    )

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
            code=code,
            message=message,
            data=None if isinstance(exc.detail, str) else exc.detail,
            headers=exc.headers,
        )


# 未预期异常兜底
async def unhandled_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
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
            code=BizCode.INTERNAL_ERROR,
            message="服务器内部错误",
        )


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(
        AppError,
        cast(ExceptionHandler, app_exception_handler),
    )

    app.add_exception_handler(
        RequestValidationError,
        cast(ExceptionHandler, validation_exception_handler),
    )

    # StarletteHTTPException 是 FastAPI HTTPException 的父类
    app.add_exception_handler(
        StarletteHTTPException,
        cast(ExceptionHandler, http_exception_handler),
    )

    app.add_exception_handler(
        Exception,
        cast(ExceptionHandler, unhandled_exception_handler),
    )
