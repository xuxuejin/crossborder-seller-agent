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


class JWTService:
    def __init__(self, settings: Settings):
        self.secret_key = settings.secret_key
        self.algorithm = settings.jwt_algorithm
        self.access_token_expire_minutes = settings.access_token_expire_minutes

    def create_access_token(self, *, subject: str) -> str:
        """创建 JWT access token。"""
        now = datetime.now(UTC)

        payload = {
            "sub": subject,
            "iat": now,
            "exp": now + timedelta(minutes=self.access_token_expire_minutes),
            "type": "access",
        }

        return jwt.encode(
            payload,
            self.secret_key,
            algorithm=self.algorithm,
        )

    def decode_access_token(
        self,
        token: str,
    ) -> AccessTokenClaims:
        """验证 JWT 签名和有效期，并返回标准化后的 claims。"""
        try:
            payload = jwt.decode(
                token,
                self.secret_key,
                algorithms=[self.algorithm],
                options={
                    "require": ["sub", "iat", "exp"],
                },
            )
            return AccessTokenClaims.model_validate(payload)
        except (jwt.InvalidTokenError, ValidationError) as exc:
            raise InvalidAccessTokenError from exc
