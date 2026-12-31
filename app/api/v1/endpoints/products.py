import logging

from fastapi import APIRouter, status
from fastapi.responses import JSONResponse

from app.db.session import SessionDep
from app.enums.response_codes import BizCode
from app.schemas.product import ProductIngestIn, SourceItemRead
from app.schemas.shared import ApiResponse
from app.services.products import DuplicateSourceItemError, create_source_item

router = APIRouter(prefix="/products", tags=["products"])
logger = logging.getLogger(__name__)


@router.get("")
async def list_products(session: SessionDep):
    return []


@router.post("", status_code=status.HTTP_201_CREATED)
async def add_product(data: ProductIngestIn, session: SessionDep):

    try:
        product = await create_source_item(data, session)
    except DuplicateSourceItemError:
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
        data=SourceItemRead.model_validate(product),
    )
