from sqlalchemy import Column, Integer, String 
from .base import BaseModel

class User(BaseModel):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True)
    password = Column(String(255), nullable=False)  # 存储哈希密码
    email = Column(String(100), unique=True, nullable=False)
    remark = Column(String(255),nullable=True)
    status = Column(Integer)
    avatar = Column(String(255), nullable=True)
    
