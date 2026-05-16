from sqlalchemy import Column, Integer, String, Text, Numeric
from .base import BaseModel

class Merchant(BaseModel):
    __tablename__ = "merchants"
    
    id = Column(Integer, primary_key=True)
    m_username = Column(String(50), unique=True, nullable=False)
    password = Column(String(255), nullable=False)
    name = Column(String(100), nullable=True)
    header = Column(String(255), nullable=True)  # 店铺头像
    address = Column(String(255), nullable=True)
    description = Column(Text, nullable=True)
    phone = Column(String(20), nullable=True)
    opening_hours = Column(String(100), nullable=True)
    tags = Column(String(255), nullable=True)  # 逗号分隔
    license = Column(String(255), nullable=True)  # 营业执照图片
    delivery_fee = Column(Numeric(10, 2), nullable=True)
    min_order_amount = Column(Numeric(10, 2), nullable=True)
    status = Column(Integer, default=0)  # 0 审核中，1 正常，2 锁定
    login_ip = Column(String(50), nullable=True)
    is_open = Column(Integer, default=0)  # 0 关闭，1 营业
    auto_accept = Column(Integer, default=0)  # 0 手动接单，1 自动接单

