import logging
import re
import time
import uuid

from fastapi import status
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

from app.core.logging import request_id_var

logger = logging.getLogger("app.access")


REQUEST_ID_PATTERN = re.compile(r"^[A-Za-z0-9._-]{1,64}$")


def get_request_id(request: Request) -> str:
    """接受格式合规的 request ID，否则生成新的 ID"""

    candidate = request.headers.get("X-Request-ID", "")

    if REQUEST_ID_PATTERN.fullmatch(candidate):
        return candidate

    # return uuid.uuid4().hex[:8]
    return uuid.uuid4().hex


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        request_id = get_request_id(request)
        request.state.request_id = request_id
        context_token = request_id_var.set(request_id)
        start_time = time.perf_counter()
        try:
            response = await call_next(request)
            response.headers["X-Request-ID"] = request_id

            elapsed_ms = (time.perf_counter() - start_time) * 1000
            log_data = {
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "duration_ms": round(elapsed_ms, 2),
            }

            if response.status_code >= status.HTTP_500_INTERNAL_SERVER_ERROR:
                logger.error(
                    "request completed with server error",
                    extra={"extra_data": log_data},
                )
            elif response.status_code >= status.HTTP_400_BAD_REQUEST:
                logger.warning(
                    "request completed with client error",
                    extra={"extra_data": log_data},
                )
            else:
                logger.info(
                    "request completed",
                    extra={"extra_data": log_data},
                )

            return response

        finally:
            request_id_var.reset(context_token)
