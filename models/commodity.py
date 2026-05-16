from sqlalchemy import Column, Integer, String, Text, Numeric, ForeignKey
from sqlalchemy.orm import relationship
from .base import BaseModel

class Commodity(BaseModel):
    __tablename__ = "commodities"
    
    id = Column(Integer, primary_key=True)
    m_id = Column(Integer, ForeignKey("merchants.id"), nullable=False)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=True)
    name = Column(String(100), nullable=False)
    image = Column(String(255), nullable=True)
    price = Column(Numeric(10, 2), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(Integer, default=1)  # 0 下架，1 上架，2 售罄
    stock = Column(Integer, default=0)  # 库存（可选）
    
    # 关系
    merchant = relationship("Merchant", backref="commodities")
    category = relationship("Category", backref="commodities")

