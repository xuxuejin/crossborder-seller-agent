from fastapi import APIRouter

from app.clients.redis import RedisDep
from app.core.codes import BizCode
from app.core.dependencies import JWTDep
from app.db.session import SessionDep
from app.schemas.auth import LoginIngestIn, RegisterIngestIn, TokenOut
from app.schemas.shared import ApiResponse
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


@router.post("/register", response_model=ApiResponse[UserOut])
async def user_register(payload: RegisterIngestIn, session: SessionDep) -> ApiResponse:
    user_info = await register_action(payload, session)
    user_dict = UserOut.model_validate(user_info)
    return ApiResponse(code=BizCode.SUCCESS, message="success", data=user_dict)
