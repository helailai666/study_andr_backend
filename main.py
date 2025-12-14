# app/main.py

import logging
import time
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from api.v1.router import api_router
from core.db_init import init_db
from core.database import engine
from core.config import settings

# -------------------------
# 日志初始化
# -------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("app")

# -------------------------
# 创建 FastAPI 实例
# -------------------------
app = FastAPI(
    title="FastAPI Backend Service",
    description="Production-ready FastAPI application",
    version="1.0.0",
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
)

# -------------------------
# 注册路由
# -------------------------
app.include_router(
    api_router,
    prefix="/api/v1"
)

# -------------------------
# 启动事件：数据库健康检查（带重试）
# -------------------------
@app.on_event("startup")
def on_startup():
    max_retries = 5
    retry_delay = 3

    # 1️⃣ 等数据库可用
    for attempt in range(1, max_retries + 1):
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            logger.info("Database connection successful")
            break
        except Exception as e:
            logger.warning(
                f"Database not ready (attempt {attempt}/{max_retries}): {e}"
            )
            time.sleep(retry_delay)
    else:
        raise RuntimeError("Database connection failed")

    # 2️⃣ 自动同步数据库结构（⭐ 新增）
    init_db()

# -------------------------
# 关闭事件：资源释放
# -------------------------
@app.on_event("shutdown")
def on_shutdown():
    logger.info("Shutting down application")
    engine.dispose()

# -------------------------
# 全局异常处理（兜底）
# -------------------------
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception(f"Unhandled error: {exc}")

    return JSONResponse(
        status_code=500,
        content={
            "code": 500,
            "message": "Internal Server Error",
            "path": request.url.path,
        },
    )

# -------------------------
# 健康检查接口（给 LB / k8s 用）
# -------------------------
@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok"}
