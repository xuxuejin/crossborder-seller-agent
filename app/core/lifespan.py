from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import redis.asyncio as aioredis
from fastapi import FastAPI
from sqlalchemy.ext.asyncio import AsyncEngine

from app.clients.redis import create_redis_client
from app.config.settings import Settings
from app.db.session import create_db_resources


def build_lifespan(settings: Settings):
    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncGenerator[None]:

        engine: AsyncEngine | None = None
        redis_client: aioredis.Redis | None = None

        try:
            # 1. 启动数据库
            engine, session_factory = create_db_resources(
                settings.database_url,
                echo=settings.debug,
            )
            # 2. 启动 Redis
            redis_client = create_redis_client(settings.redis_url)
            await redis_client.ping()

            # 两个资源都准备好以后，才提供给请求依赖使用
            app.state.db_session_factory = session_factory
            app.state.redis = redis_client

            yield

        finally:
            app.state.db_session_factory = None
            app.state.redis = None

            try:
                if redis_client is not None:
                    await redis_client.aclose()
            finally:
                if engine is not None:
                    await engine.dispose()

    return lifespan
