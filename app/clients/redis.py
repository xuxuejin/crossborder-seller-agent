from typing import Annotated

import redis.asyncio as aioredis
from fastapi import Depends, Request


def create_redis_client(
    redis_url: str,
) -> aioredis.Redis:
    return aioredis.from_url(redis_url, decode_responses=True)


def get_redis(request: Request) -> aioredis.Redis:
    client: aioredis.Redis | None = getattr(request.app.state, "redis", None)
    if client is None:
        raise RuntimeError("Redis client is not initialized in lifespan")
    return client


RedisDep = Annotated[aioredis.Redis, Depends(get_redis)]
