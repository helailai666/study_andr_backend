from sqlalchemy import Column, Integer, ForeignKey, Numeric
from sqlalchemy.orm import relationship
from .base import BaseModel

class Cart(BaseModel):
    __tablename__ = "carts"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    commodity_id = Column(Integer, ForeignKey("commodities.id"), nullable=False)
    quantity = Column(Integer, default=1, nullable=False)
    
    # 关系
    user = relationship("User", backref="carts")
    commodity = relationship("Commodity", backref="carts")

