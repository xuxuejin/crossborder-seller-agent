from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.product import SourceItem
from app.schemas.product import ProductIngestIn


class DuplicateSourceItemError(Exception):
    pass


async def create_source_item(data: ProductIngestIn, session: AsyncSession):
    # product = SourceItem(
    #     sku=data.sku,
    #     source_platform=data.source_platform,
    #     title=data.title,
    #     parent_sku=data.parent_sku,
    #     source_url=data.source_url,
    #     price=data.price,
    #     currency=data.currency,
    # )
    payload = data.model_dump(mode="json")
    payload["preview_images"] = [
        img.model_dump(mode="json") for img in data.preview_images
    ]

    async with session.begin():
        stmt = select(SourceItem).where(
            SourceItem.source_platform == data.source_platform,
            SourceItem.sku == data.sku,
        )
        existing_item = await session.scalar(stmt)

        if existing_item is not None:
            raise DuplicateSourceItemError

        product = SourceItem(**payload)
        session.add(product)
        await session.flush()

    return product
