from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db_session

router = APIRouter(prefix="/products", tags=["products"])


@router.get("/")
async def list_products(session: Annotated[AsyncSession, Depends(get_db_session)]):
    return []
