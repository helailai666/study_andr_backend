from sqlalchemy import Column, Integer, String, ForeignKey
from .base import BaseModel

class UserAddress(BaseModel):
    __tablename__ = "user_addresses"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    receiver = Column(String(50), nullable=False)
    phone = Column(String(20), nullable=False)
    detail = Column(String(255), nullable=False)  # 详细地址
    tag = Column(String(30), nullable=True)      # 标签 如 宿舍/家/公司
    is_default = Column(Integer, default=0)      # 0 否 1 是
