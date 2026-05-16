from fastapi import APIRouter
from api.v1.router import api_router as v1_router

# 创建 /api 路由，包含 v1
api_router = APIRouter()
api_router.include_router(v1_router, prefix="/v1")

