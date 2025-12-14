# app/models/base.py
from datetime import datetime
from sqlalchemy import Column, DateTime
from sqlalchemy.orm import declared_attr
from core.database import Base

class BaseModel(Base):
    __abstract__ = True  # 不创建表

    @declared_attr
    def create_time(cls):
        return Column(DateTime, default=datetime.utcnow, nullable=False)

    @declared_attr
    def update_time(cls):
        return Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    @declared_attr
    def deleted_time(cls):
        return Column(DateTime, nullable=True)
