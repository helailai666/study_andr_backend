# app/core/database.py

import time
import logging
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.exc import OperationalError, DisconnectionError

from core.config import settings

logger = logging.getLogger(__name__)

Base = declarative_base()

# -------------------------
# 创建 Engine（关键参数）
# -------------------------
engine = create_engine(
    settings.DATABASE_URL,
    pool_size=10,             # 连接池大小
    max_overflow=20,          # 超出 pool_size 的临时连接
    pool_timeout=30,          # 获取连接等待时间（秒）
    pool_recycle=1800,        # 连接最大存活时间（秒，防止 MySQL 超时）
    pool_pre_ping=True,       # ⭐ 断线自动检测并重连
    echo=False,
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

# -------------------------
# FastAPI 依赖
# -------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except (OperationalError, DisconnectionError) as e:
        logger.error(f"DB connection error: {e}")
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
