from fastapi import APIRouter

from app.api.dependencies import SettingsDep
from app.clients.redis import RedisDep
from app.db.session import SessionDep
from app.enums.response_codes import BizCode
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
    settings: SettingsDep,
) -> ApiResponse[TokenOut]:
    access_token = await login_action(
        payload,
        redis_client,
        session,
        settings,
    )

    return ApiResponse[TokenOut](
        code=BizCode.SUCCESS,
        message="success",
        data=TokenOut(access_token=access_token),
    )


@router.post(
    "/register",
)
async def user_register(payload: RegisterIngestIn, session: SessionDep) -> ApiResponse:
    user_info = await register_action(payload, session)
    user_dict = UserOut.model_validate(user_info).model_dump()
    return ApiResponse(code=0, message="success", data=user_dict)
