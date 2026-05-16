from sqlalchemy import Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship
from .base import BaseModel

class CommodityEvaluate(BaseModel):
    __tablename__ = "commodity_evaluates"
    
    id = Column(Integer, primary_key=True)
    commodity_id = Column(Integer, ForeignKey("commodities.id"), nullable=False)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    description = Column(Text, nullable=True)
    image = Column(String(255), nullable=True)
    rating = Column(Integer, default=5)  # 评分 1-5
    
    # 关系
    commodity = relationship("Commodity", backref="evaluates")
    user = relationship("User", backref="evaluates")
    order = relationship("Order", backref="evaluates")

