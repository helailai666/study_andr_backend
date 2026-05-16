from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from decimal import Decimal

class OrderItemCreate(BaseModel):
    commodityId: int = Field(..., alias="commodity_id")
    quantity: int
    price: float  # 安卓端使用Double

    class Config:
        populate_by_name = True

class OrderCreate(BaseModel):
    merchantId: int = Field(..., alias="m_id")
    address: str
    remark: Optional[str] = None
    items: List[OrderItemCreate]

    class Config:
        populate_by_name = True

class OrderPay(BaseModel):
    order_id: Optional[int] = None
    pay_method: Optional[str] = None

class OrderStatusUpdate(BaseModel):
    status: int  # 0 已接单，1排队中，2备餐中，3配送中，4已完成，5异常

class OrderOut(BaseModel):
    id: Optional[int] = None
    mId: Optional[int] = Field(None, alias="m_id")
    userId: Optional[int] = Field(None, alias="user_id")
    commodityId: Optional[int] = Field(None, alias="commodity_id")  # 安卓端需要（单商品订单）
    amount: float  # 安卓端使用Double
    status: int = 0
    address: Optional[str] = None
    remark: Optional[str] = None
    createTime: Optional[str] = Field(None, alias="create_time")
    updateTime: Optional[str] = Field(None, alias="update_time")
    merchantName: Optional[str] = None  # 安卓端需要
    commodityName: Optional[str] = None  # 安卓端需要
    commodityImage: Optional[str] = None  # 安卓端需要
    quantity: int = 1  # 安卓端需要
    
    class Config:
        from_attributes = True
        populate_by_name = True

class OrderDetailOut(OrderOut):
    items: Optional[List[dict]] = None
    merchant: Optional[dict] = None

