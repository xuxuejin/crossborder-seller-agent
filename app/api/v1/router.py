from fastapi import APIRouter

from app.api.v1.endpoints import captcha, products

api_router = APIRouter()

api_router.include_router(products.router)
api_router.include_router(captcha.router)
