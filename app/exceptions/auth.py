from fastapi import status

from app.core.response_codes import BizCode
from app.exceptions.base import AppError


class CaptchaError(AppError):
    """验证码错误。"""

    code = BizCode.CAPTCHA_ERROR
    status_code = status.HTTP_400_BAD_REQUEST
    message = "验证码不正确"


class UserAlreadyExistsError(AppError):
    """用户名或邮箱已经存在。"""

    code = BizCode.USER_ALREADY_EXISTS
    status_code = status.HTTP_409_CONFLICT
    message = "用户名或邮箱已存在"


class InvalidCredentialsError(AppError):
    """用户名或密码错误。"""

    code = BizCode.USERNAME_OR_PASSWORD_ERROR
    status_code = status.HTTP_401_UNAUTHORIZED
    message = "用户名或密码错误"


class InvalidAccessTokenError(AppError):
    code = BizCode.TOKEN_INVALID
    status_code = status.HTTP_401_UNAUTHORIZED
    message = "Token 无效或已过期"


class PermissionDeniedError(AppError):
    code = BizCode.PERMISSION_DENIED
    status_code = status.HTTP_403_FORBIDDEN
    message = "权限不足"
