import logging
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db_session

router = APIRouter(prefix="/products", tags=["products"])
logger = logging.getLogger(__name__)

# logger.info("有意义的业务事件")
# logger.error("某个错误状态")
# logger.exception("处理业务操作失败")


@router.get("/")
async def list_products(session: Annotated[AsyncSession, Depends(get_db_session)]):
    return []
