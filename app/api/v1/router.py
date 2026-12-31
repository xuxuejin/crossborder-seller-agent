from fastapi import APIRouter, Depends

from app.api.v1.endpoints import auth, captcha, products, user
from app.core.dependencies import get_current_user

api_router = APIRouter()

# 公开路由：不需要登录
public_router = APIRouter()

public_router.include_router(auth.router)
public_router.include_router(captcha.router)
public_router.include_router(products.router)

# 受保护路由：必须登录
protected_router = APIRouter(dependencies=[Depends(get_current_user)])

protected_router.include_router(user.router)

# 汇总路由
api_router.include_router(public_router)
api_router.include_router(protected_router)
