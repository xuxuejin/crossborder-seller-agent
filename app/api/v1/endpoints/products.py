import logging
from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db_session
from app.schemas.product import ProductIngestIn, SourceItemRead
from app.schemas.shared import ApiResponse
from app.services.products import create_source_item

router = APIRouter(prefix="/products", tags=["products"])
logger = logging.getLogger(__name__)


@router.get("/")
async def list_products(session: Annotated[AsyncSession, Depends(get_db_session)]):
    return []


@router.post("/", status_code=status.HTTP_201_CREATED)
async def add_product(
    data: ProductIngestIn, session: Annotated[AsyncSession, Depends(get_db_session)]
):

    product = await create_source_item(data, session)

    return ApiResponse(
        code=status.HTTP_201_CREATED,
        message="Product created",
        data=SourceItemRead.model_validate(product),
    )
