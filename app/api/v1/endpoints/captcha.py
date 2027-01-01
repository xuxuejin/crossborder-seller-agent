import logging

from fastapi import HTTPException, status
from fastapi.routing import APIRouter
from redis import RedisError

from app.api.rate_limit import rate_limit
from app.clients.redis import RedisDep
from app.core.constants import (
    DEFAULT_CAPTCHA_EXPIRE_SECONDS,
    DEFAULT_CAPTCHA_KEY_PREFIX,
)
from app.core.response_codes import BizCode
from app.schemas.captcha import CaptchaOut
from app.schemas.response import ApiResponse
from app.services.captcha import Captcha

router = APIRouter(prefix="/captcha", tags=["captcha"])


logger = logging.getLogger(__name__)


@router.get("", response_model=ApiResponse[CaptchaOut])
@rate_limit(times=5, seconds=60, scope="captcha:get")
async def get_captcha(redis_client: RedisDep):
    """
    生成并返回验证码图片
    """
    captcha_gen = Captcha(
        redis_client,
        key_prefix=DEFAULT_CAPTCHA_KEY_PREFIX,
        expire=DEFAULT_CAPTCHA_EXPIRE_SECONDS,
    )

    try:
        captcha_id, base64_data = await captcha_gen.generate_captcha_base64()
    except RedisError as exc:
        logger.exception("Redis failed while generating CAPTCHA")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Failed to generate captcha due to server error",
        ) from exc

    if not captcha_id:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate captcha",
        )

    return ApiResponse[CaptchaOut](
        code=BizCode.SUCCESS,
        message="成功",
        data=CaptchaOut(img=base64_data, uuid=captcha_id),
    )
