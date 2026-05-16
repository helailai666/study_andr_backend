from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from decimal import Decimal

class CommodityCreate(BaseModel):
    m_id: Optional[int] = Field(None, alias="mId")
    category_id: Optional[int] = Field(None, alias="categoryId")
    name: str
    image: Optional[str] = None
    price: float  # 安卓端使用Double
    description: Optional[str] = None
    stock: Optional[int] = 0

    class Config:
        populate_by_name = True

class CommodityUpdate(BaseModel):
    category_id: Optional[int] = Field(None, alias="categoryId")
    name: Optional[str] = None
    image: Optional[str] = None
    price: Optional[float] = None
    description: Optional[str] = None
    stock: Optional[int] = None
    status: Optional[int] = None

    class Config:
        populate_by_name = True

class CommodityOut(BaseModel):
    id: Optional[int] = None
    mId: Optional[int] = Field(None, alias="m_id")
    name: str
    image: Optional[str] = None
    price: float  # 安卓端使用Double
    description: Optional[str] = None
    status: int = 1
    createTime: Optional[str] = Field(None, alias="create_time")
    updateTime: Optional[str] = Field(None, alias="update_time")
    category: Optional[str] = None  # 安卓端需要
    
    class Config:
        from_attributes = True
        populate_by_name = True

class CommoditySearch(BaseModel):
    q: Optional[str] = None
    merchant_id: Optional[int] = Field(None, alias="merchantId")
    
    class Config:
        populate_by_name = True

