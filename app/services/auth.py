from fastapi import HTTPException, status
from pwdlib import PasswordHash
from redis.asyncio import Redis
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import Settings
from app.core.constants import DEFAULT_CAPTCHA_KEY_PREFIX
from app.core.security import create_access_token
from app.models.user import User
from app.schemas.auth import LoginIngestIn, RegisterIngestIn
from app.utils.captcha import Captcha


async def register_action(payload: RegisterIngestIn, session: AsyncSession):
    conditions = [User.username == payload.username, User.email == payload.email]

    existing = await session.scalar(select(User).where(or_(*conditions)))

    if existing is not None and (
        existing.username == payload.username or existing.email == payload.email
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="用户名、邮箱或手机号已存在",
        )

    password_hash = PasswordHash.recommended().hash(payload.password)
    user = User(
        username=payload.username,
        email=payload.email,
        password=password_hash,
    )
    session.add(user)

    try:
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="用户名、邮箱或手机号已存在",
        ) from exc
    except Exception:
        await session.rollback()
        raise

    await session.refresh(user)
    return user


# async def login_action(
#     payload: LoginIngestIn, redis_client: RedisDep, session: AsyncSession
# ):
async def login_action(
    payload: LoginIngestIn,
    redis_client: Redis,
    session: AsyncSession,
    settings: Settings,
) -> str:

    captcha = Captcha(
        redis_client,
        DEFAULT_CAPTCHA_KEY_PREFIX,
    )
    captcha_is_valid = await captcha.verify_captcha(
        payload.captcha_id,
        payload.captcha_code,
    )
    # 1. 校验验证码
    if not captcha_is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="验证码不正确",
        )

    # 2. 校验账号
    user = await session.scalar(select(User).where(User.username == payload.username))

    # 2.1 查询库里有没有这个账号
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在",
        )
    # 2.2 密码能不能对应上
    password_is_valid = PasswordHash.recommended().verify(
        payload.password,
        user.password,
    )
    if not password_is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名或密码错误",
        )
    # 2.3 生成 token
    return create_access_token(
        subject=str(user.id),
        settings=settings,
    )
