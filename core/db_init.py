# app/core/db_init.py

import logging
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from datetime import datetime

from core.database import engine, Base
import models  # ⚠️ 关键：触发所有 Model 加载
from core.database import engine, Base, SessionLocal
import models.user as user_model
from crud.user import get_user_by_email
from core.security import get_password_hash
from sqlalchemy import text

logger = logging.getLogger(__name__)


def init_db():
    """
    初始化数据库结构（安全）
    - 不会删除表
    - 不会修改已有字段
    """
    try:
        logger.info("Initializing database schema...")
        Base.metadata.create_all(bind=engine)
        logger.info("Database schema initialized successfully")
    except SQLAlchemyError as e:
        logger.exception("Database schema initialization failed")
        raise RuntimeError("DB init failed") from e
    ensure_user_avatar_column()
    ensure_merchant_extra_columns()
    create_default_user()

def create_default_user():
     # -----------------------------
    # 创建默认用户
    # -----------------------------
    default_email = "admin@example.com"
    default_username = "admin"
    default_password = "123456"  # 生产环境请改为安全密码

    db: Session = SessionLocal()
    try:
        existing = get_user_by_email(db, default_email)
        if not existing:
            logger.info(f"Creating default admin user: {default_email}")
            admin_user = user_model.User(
                username=default_username,
                email=default_email,
                password=get_password_hash(default_password),
                create_time=datetime.utcnow(),
                update_time=datetime.utcnow(),
            )
            db.add(admin_user)
            db.commit()
            db.refresh(admin_user)
            logger.info("Default admin user created successfully")
        else:
            logger.info("Default admin user already exists, skipping creation")
    except Exception as e:
        logger.exception("Failed to create default admin user")
    finally:
        db.close()

def ensure_user_avatar_column():
    """尝试为 users 表添加 avatar 字段（若不存在）"""
    try:
        with engine.connect() as conn:
            try:
                conn.execute(text("SELECT avatar FROM users LIMIT 1"))
                return
            except Exception:
                pass
            try:
                conn.execute(text("ALTER TABLE users ADD COLUMN avatar VARCHAR(255) NULL"))
                logger.info("Added 'avatar' column to users table")
            except Exception as e:
                logger.warning(f"Add 'avatar' column skipped or failed: {e}")
    except Exception as e:
        logger.warning(f"ensure_user_avatar_column encountered error: {e}")

def ensure_merchant_extra_columns():
    """为 merchants 表添加新增字段（若不存在）"""
    add_columns = [
        ("phone", "VARCHAR(20) NULL"),
        ("opening_hours", "VARCHAR(100) NULL"),
        ("tags", "VARCHAR(255) NULL"),
        ("license", "VARCHAR(255) NULL"),
        ("delivery_fee", "DECIMAL(10,2) NULL"),
        ("min_order_amount", "DECIMAL(10,2) NULL"),
    ]
    try:
        with engine.connect() as conn:
            # 简单检测第一个字段，不存在则依次尝试添加
            try:
                conn.execute(text("SELECT phone FROM merchants LIMIT 1"))
                return
            except Exception:
                pass
            for col, ddl in add_columns:
                try:
                    conn.execute(text(f"ALTER TABLE merchants ADD COLUMN {col} {ddl}"))
                    logger.info(f"Added '{col}' column to merchants table")
                except Exception as e:
                    logger.warning(f"Add column '{col}' skipped or failed: {e}")
    except Exception as e:
        logger.warning(f"ensure_merchant_extra_columns encountered error: {e}")
