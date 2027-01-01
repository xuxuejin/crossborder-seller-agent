from pydantic import BaseModel

from app.core.response_codes import BizCode


class ApiResponse[T](BaseModel):
    code: BizCode  # 这是业务响应码，不是 HTTP 状态码
    message: str
    data: T | None = None
