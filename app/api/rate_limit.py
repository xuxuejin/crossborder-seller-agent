import inspect
from collections.abc import Callable, Coroutine
from functools import wraps
from typing import Any, ParamSpec, TypeVar

import redis.asyncio as aioredis
from fastapi import HTTPException, Request, status
from fastapi.params import Depends
from redis.exceptions import RedisError

from app.clients.redis import get_redis

P = ParamSpec("P")
R = TypeVar("R")

_FIXED_WINDOW_LUA = """
local current = redis.call("INCR", KEYS[1])
if current == 1 then
    redis.call("EXPIRE", KEYS[1], ARGV[1])
end
local ttl = redis.call("TTL", KEYS[1])
return {current, ttl}
"""


def _get_client_ip(request: Request) -> str:
    forwarded_for = request.headers.get("x-forwarded-for")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()
    if request.client and request.client.host:
        return request.client.host
    return "unknown"


def _build_wrapper_signature(
    func: Callable[..., Any],
    *,
    request_param: str,
    redis_param: str,
) -> inspect.Signature:
    sig = inspect.signature(func)
    params = list(sig.parameters.values())
    names = {p.name for p in params}

    if request_param not in names:
        params.append(
            inspect.Parameter(
                request_param,
                kind=inspect.Parameter.KEYWORD_ONLY,
                annotation=Request,
            )
        )

    # 直接用 get_redis，不再碰 RedisDep.dependency / RedisDep.__args__
    if redis_param not in names:
        params.append(
            inspect.Parameter(
                redis_param,
                kind=inspect.Parameter.KEYWORD_ONLY,
                default=Depends(get_redis),
                annotation=aioredis.Redis,
            )
        )

    return inspect.Signature(params, return_annotation=sig.return_annotation)


def rate_limit(
    times: int,
    seconds: int,
    *,
    scope: str | None = None,
    fail_open: bool = True,
) -> Callable[
    [Callable[P, Coroutine[Any, Any, R]]], Callable[..., Coroutine[Any, Any, R]]
]:
    def decorator(
        func: Callable[P, Coroutine[Any, Any, R]],
    ) -> Callable[..., Coroutine[Any, Any, R]]:
        request_param = "_rl_request"
        redis_param = "_rl_redis"
        orig_sig = inspect.signature(func)

        @wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> R:
            request: Request = kwargs.pop(request_param)
            redis_client: aioredis.Redis = kwargs.pop(redis_param)

            ip = _get_client_ip(request)
            route_scope = scope or request.url.path
            key = f"rate_limit:{route_scope}:{ip}"

            try:
                current, ttl = await redis_client.eval(
                    _FIXED_WINDOW_LUA, 1, key, seconds
                )
            except RedisError:
                if not fail_open:
                    raise HTTPException(
                        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                        detail="Rate limiter unavailable",
                    ) from None
            else:
                if int(current) > times:
                    retry_after = max(int(ttl), 1)
                    raise HTTPException(
                        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                        detail="Too many requests, please try again later",
                        headers={"Retry-After": str(retry_after)},
                    )

            for name, param in orig_sig.parameters.items():
                if param.annotation is Request and name not in kwargs:
                    kwargs[name] = request

            result = func(*args, **kwargs)
            if inspect.isawaitable(result):
                return await result
            return result  # type: ignore[return-value]

        wrapper.__signature__ = _build_wrapper_signature(  # type: ignore[attr-defined]
            func,
            request_param=request_param,
            redis_param=redis_param,
        )
        return wrapper

    return decorator
