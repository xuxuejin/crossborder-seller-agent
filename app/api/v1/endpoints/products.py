import logging

from fastapi import APIRouter, status
from pydantic import TypeAdapter

from app.core.response_codes import BizCode
from app.db.session import SessionDep
from app.schemas.product import ProductIngestIn, SourceItemOut
from app.schemas.response import ApiResponse
from app.services.products import (
    create_source_item,
    get_source_items,
)

router = APIRouter(prefix="/products", tags=["products"])
logger = logging.getLogger(__name__)


@router.get("")
async def list_products(session: SessionDep):

    items = await get_source_items(session)

    # 简单写法
    # data = [SourceItemOut.model_validate(item) for item in items]

    data = TypeAdapter(list[SourceItemOut]).validate_python(items)

    return ApiResponse(
        code=BizCode.SUCCESS,
        message="成功",
        data=data,
    )


@router.post("", status_code=status.HTTP_201_CREATED)
async def add_product(data: ProductIngestIn, session: SessionDep):

    product = await create_source_item(data, session)

    return ApiResponse(
        code=BizCode.SUCCESS,
        message="成功",
        data=SourceItemOut.model_validate(product),
    )
