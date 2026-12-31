from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.clients.redis import create_redis_client
from app.config.settings import Settings
from app.db.session import create_db_resources


def build_lifespan(settings: Settings):
    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
        # 1. 启动数据库
        engine, session_factory = create_db_resources(
            settings.database_url, echo=settings.debug
        )
        app.state.db_session_factory = session_factory

        # 2. 启动 Redis
        redis_client = create_redis_client(settings.redis_url)
        await redis_client.ping()
        app.state.redis = redis_client

        try:
            yield
        finally:
            # 3. 关闭时按相反顺序清理（先 Redis，再 DB）
            await redis_client.aclose()
            await engine.dispose()

    return lifespan
