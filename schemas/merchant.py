from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class MerchantCreate(BaseModel):
    m_username: str = Field(..., alias="mUsername")
    password: str

    class Config:
        populate_by_name = True

class MerchantUpdate(BaseModel):
    name: Optional[str] = None
    header: Optional[str] = None
    address: Optional[str] = None
    description: Optional[str] = None
    phone: Optional[str] = None
    opening_hours: Optional[str] = None
    tags: Optional[str] = None
    license: Optional[str] = None
    delivery_fee: Optional[float] = None
    min_order_amount: Optional[float] = None

class MerchantOut(BaseModel):
    id: Optional[int] = None
    mUsername: str = Field(..., alias="m_username")
    password: Optional[str] = None
    name: Optional[str] = None
    header: Optional[str] = None
    address: Optional[str] = None
    description: Optional[str] = None
    phone: Optional[str] = None
    openingHours: Optional[str] = Field(None, alias="opening_hours")
    tags: Optional[str] = None
    license: Optional[str] = None
    deliveryFee: Optional[float] = Field(None, alias="delivery_fee")
    minOrderAmount: Optional[float] = Field(None, alias="min_order_amount")
    status: int = 0
    createTime: Optional[str] = Field(None, alias="create_time")
    updateTime: Optional[str] = Field(None, alias="update_time")
    isOpen: bool = Field(False, alias="is_open")
    
    class Config:
        from_attributes = True
        populate_by_name = True

