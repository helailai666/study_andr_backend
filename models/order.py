from sqlalchemy import Column, Integer, String, Text, Numeric, ForeignKey
from sqlalchemy.orm import relationship
from .base import BaseModel

class Order(BaseModel):
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True)
    m_id = Column(Integer, ForeignKey("merchants.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    order_no = Column(String(50), unique=True, nullable=False)  # 订单号
    amount = Column(Numeric(10, 2), nullable=False)  # 订单总金额
    status = Column(Integer, default=0)  # 0 已接单，1排队中，2备餐中，3配送中，4已完成，5异常
    address = Column(String(255), nullable=False)
    remark = Column(Text, nullable=True)
    pay_status = Column(Integer, default=0)  # 0 未支付，1 已支付
    pay_method = Column(String(20), nullable=True)  # 支付方式
    
    # 关系
    merchant = relationship("Merchant", backref="orders")
    user = relationship("User", backref="orders")
    order_items = relationship("OrderItem", backref="order", cascade="all, delete-orphan")

