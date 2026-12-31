import logging

from fastapi import APIRouter, status
from fastapi.responses import JSONResponse
from pydantic import TypeAdapter

from app.core.codes import BizCode
from app.core.exceptions.products import SourceItemAlreadyExistsError
from app.db.session import SessionDep
from app.schemas.product import ProductIngestIn, SourceItemOut
from app.schemas.shared import ApiResponse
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

    try:
        product = await create_source_item(data, session)
    except SourceItemAlreadyExistsError:
        response = ApiResponse(
            code=BizCode.SOURCE_ITEM_ALREADY_EXISTS,
            message="该来源商品已存在",
            data=None,
        )
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content=response.model_dump(mode="json"),
        )

    return ApiResponse(
        code=BizCode.SUCCESS,
        message="成功",
        data=SourceItemOut.model_validate(product),
    )
