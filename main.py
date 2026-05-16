# app/main.py

import logging
import time
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from jinja2 import Template
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
import os

from api.v1.router import api_router as v1_router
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
# 支持 /api/v1/* 路径
app.include_router(
    v1_router,
    prefix="/api/v1"
)
# 支持 /api/* 路径（兼容安卓端）
app.include_router(
    v1_router,
    prefix="/api"
)

# -------------------------
# 静态文件和模板
# -------------------------
# 创建必要的目录
os.makedirs("static", exist_ok=True)
os.makedirs("templates", exist_ok=True)

# 挂载静态文件
if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")

# -------------------------
# 管理后台页面路由
# -------------------------
def read_template(filename: str) -> str:
    """读取模板文件"""
    template_path = os.path.join("templates", filename)
    if os.path.exists(template_path):
        with open(template_path, "r", encoding="utf-8") as f:
            return f.read()
    return f"<h1>Template {filename} not found</h1>"

@app.get("/admin/login.html", response_class=HTMLResponse)
async def admin_login(request: Request):
    return HTMLResponse(content=read_template("admin/login.html"))

@app.get("/admin/index.html", response_class=HTMLResponse)
async def admin_index(request: Request):
    return HTMLResponse(content=read_template("admin/index.html"))

@app.get("/admin/dashboard.html", response_class=HTMLResponse)
async def admin_dashboard(request: Request):
    return HTMLResponse(content=read_template("admin/dashboard.html"))

@app.get("/admin/merchant.html", response_class=HTMLResponse)
async def admin_merchant(request: Request):
    return HTMLResponse(content=read_template("admin/merchant.html"))

@app.get("/admin/user.html", response_class=HTMLResponse)
async def admin_user(request: Request):
    return HTMLResponse(content=read_template("admin/user.html"))

@app.get("/admin/order.html", response_class=HTMLResponse)
async def admin_order(request: Request):
    return HTMLResponse(content=read_template("admin/order.html"))

@app.get("/admin/commodity.html", response_class=HTMLResponse)
async def admin_commodity(request: Request):
    return HTMLResponse(content=read_template("admin/commodity.html"))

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
