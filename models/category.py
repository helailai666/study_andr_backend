from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from .base import BaseModel

class Category(BaseModel):
    __tablename__ = "categories"
    
    id = Column(Integer, primary_key=True)
    m_id = Column(Integer, ForeignKey("merchants.id"), nullable=False)
    name = Column(String(50), nullable=False)
    sort_order = Column(Integer, default=0)  # 排序
    
    # 关系
    merchant = relationship("Merchant", backref="categories")

