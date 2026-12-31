from pwdlib import PasswordHash
from redis.asyncio import Redis
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import DEFAULT_CAPTCHA_KEY_PREFIX
from app.core.dependencies import JWTService
from app.core.exceptions.auth import (
    CaptchaError,
    InvalidCredentialsError,
    UserAlreadyExistsError,
)
from app.models.user import User
from app.schemas.auth import LoginIngestIn, RegisterIngestIn
from app.utils.captcha import Captcha

password_hash = PasswordHash.recommended()


async def register_action(payload: RegisterIngestIn, session: AsyncSession):

    conditions = [
        User.username == payload.username,
        User.email == payload.email,
    ]

    existing = await session.scalar(select(User).where(or_(*conditions)))

    if existing is not None:
        raise UserAlreadyExistsError

    # 3. 密码哈希
    hashed_password = password_hash.hash(payload.password)

    # 4. 创建用户
    user = User(
        username=payload.username,
        email=payload.email,
        password=hashed_password,
    )

    # 开启事务
    try:
        session.add(user)
        await session.flush()
        await session.commit()

    except IntegrityError as exc:
        raise UserAlreadyExistsError() from exc

    # 7. 事务提交后返回 ORM 对象
    return user


async def login_action(
    payload: LoginIngestIn,
    redis_client: Redis,
    session: AsyncSession,
    jwt_service: JWTService,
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
        raise CaptchaError

    # 2. 查询用户
    user = await session.scalar(select(User).where(User.username == payload.username))

    if user is None:
        raise InvalidCredentialsError

    # 3. 验证密码
    password_is_valid = password_hash.verify(
        payload.password,
        user.password,
    )

    if not password_is_valid:
        raise InvalidCredentialsError

    # 4. 生成 Token
    return jwt_service.create_access_token(subject=str(user.id))
