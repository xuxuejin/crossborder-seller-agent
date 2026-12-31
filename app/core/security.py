from datetime import UTC, datetime, timedelta
from typing import Literal

import jwt
from pydantic import BaseModel, ValidationError

from app.config.settings import Settings


class InvalidAccessTokenError(Exception):
    """Access token 无效或过期。"""


class AccessTokenClaims(BaseModel):
    sub: str
    iat: int
    exp: int
    type: Literal["access"]


def create_access_token(*, subject: str, settings: Settings) -> str:
    """创建 JWT access token。"""
    now = datetime.now(UTC)

    payload = {
        "sub": subject,
        "iat": now,
        "exp": now + timedelta(minutes=settings.access_token_expire_minutes),
        "type": "access",
    }

    return jwt.encode(
        payload,
        settings.secret_key,
        algorithm=settings.jwt_algorithm,
    )


def decode_access_token(
    token: str,
    *,
    settings: Settings,
) -> AccessTokenClaims:
    """验证 JWT 签名和有效期，并返回标准化后的 claims。"""
    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.jwt_algorithm],
            options={
                "require": ["sub", "iat", "exp"],
            },
        )
        return AccessTokenClaims.model_validate(payload)
    except (jwt.InvalidTokenError, ValidationError) as exc:
        raise InvalidAccessTokenError from exc
