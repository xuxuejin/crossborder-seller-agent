from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.security import AccessTokenClaims, InvalidAccessTokenError, JWTService

bearer_scheme = HTTPBearer(auto_error=False)


def get_jwt_service(request: Request) -> JWTService:
    return request.app.state.jwt_service


JWTDep = Annotated[JWTService, Depends(get_jwt_service)]

CredentialsDep = Annotated[HTTPAuthorizationCredentials, Depends(bearer_scheme)]


async def get_current_claims(
    credentials: CredentialsDep,
    jwt_service: JWTDep,
):
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="未提供认证凭证",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        claims = jwt_service.decode_access_token(credentials.credentials)
    except InvalidAccessTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token 无效或已过期",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return claims


TokenClaimsDep = Annotated[
    AccessTokenClaims,
    Depends(get_current_claims),
]
