from typing import Any

from fastapi import status

from app.core.response_codes import BizCode


class AppError(Exception):
    """应用业务异常基类。"""

    code: BizCode = BizCode.INTERNAL_ERROR
    status_code: int = status.HTTP_400_BAD_REQUEST
    message: str = "业务处理失败"

    def __init__(
        self,
        message: str | None = None,
        *,
        data: Any = None,
    ):
        self.message = message if message is not None else type(self).message
        self.data = data

        super().__init__(self.message)
