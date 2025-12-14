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