from fastapi import status

from app.core.codes import BizCode
from app.core.exceptions.base import AppError


class SourceItemNotFoundError(AppError):
    """采集商品不存在。"""

    code = BizCode.SOURCE_ITEM_NOT_FOUND
    status_code = status.HTTP_404_NOT_FOUND
    message = "商品不存在"


class SourceItemAlreadyExistsError(AppError):
    """采集商品已经存在。"""

    code = BizCode.SOURCE_ITEM_ALREADY_EXISTS
    status_code = status.HTTP_409_CONFLICT
    message = "商品已经存在"
