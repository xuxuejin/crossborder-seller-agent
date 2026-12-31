from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions.products import SourceItemAlreadyExistsError
from app.models.product import SourceItem
from app.schemas.product import ProductIngestIn


async def create_source_item(data: ProductIngestIn, session: AsyncSession):
    # 1. 转换 Pydantic 数据
    payload = data.model_dump(mode="json")

    # 2. 检查商品是否已经存在
    stmt = select(SourceItem).where(
        SourceItem.source_platform == data.source_platform,
        SourceItem.sku == data.sku,
    )

    existing_item = await session.scalar(stmt)

    if existing_item is not None:
        raise SourceItemAlreadyExistsError

    # 4. 创建商品
    product = SourceItem(**payload)

    try:
        session.add(product)
        await session.flush()
        await session.commit()

    except IntegrityError as exc:
        await session.rollback()
        raise SourceItemAlreadyExistsError() from exc

    # 6. 事务提交成功后返回 ORM 对象
    return product


async def get_source_items(
    session: AsyncSession,
) -> Sequence[SourceItem]:
    stmt = select(SourceItem)
    result = await session.scalars(stmt)

    return result.all()
