from fastapi import APIRouter

from app.api.dependencies.auth import JWTDep
from app.clients.redis import RedisDep
from app.core.response_codes import BizCode
from app.db.session import SessionDep
from app.schemas.auth import LoginIngestIn, RegisterIngestIn, TokenOut
from app.schemas.response import ApiResponse
from app.schemas.user import UserOut
from app.services.auth import login_action, register_action

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=ApiResponse[TokenOut])
async def user_login(
    payload: LoginIngestIn,
    redis_client: RedisDep,
    session: SessionDep,
    jwt_service: JWTDep,
) -> ApiResponse[TokenOut]:
    access_token = await login_action(payload, redis_client, session, jwt_service)

    return ApiResponse[TokenOut](
        code=BizCode.SUCCESS,
        message="success",
        data=TokenOut(access_token=access_token),
    )


@router.post("/logout", response_model=ApiResponse[None])
async def user_logout() -> ApiResponse[None]:
    return ApiResponse[None](
        code=BizCode.SUCCESS,
        message="已退出登录",
        data=None,
    )


@router.post("/register", response_model=ApiResponse[UserOut])
async def user_register(payload: RegisterIngestIn, session: SessionDep) -> ApiResponse:
    user_info = await register_action(payload, session)
    user_dict = UserOut.model_validate(user_info)
    return ApiResponse(code=BizCode.SUCCESS, message="success", data=user_dict)
