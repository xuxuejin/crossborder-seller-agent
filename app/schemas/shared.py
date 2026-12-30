from pydantic import BaseModel


class ApiResponse[T](BaseModel):
    code: int  # 这是业务响应码，不是 HTTP 状态码
    message: str
    data: T | None = None
