from typing import TypeVar

from pydantic import BaseModel

from app.core.codes import BizCode

T = TypeVar("T")


class ApiResponse[T](BaseModel):
    code: BizCode
    message: str
    data: T | None = None
