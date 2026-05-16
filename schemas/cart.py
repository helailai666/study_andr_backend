from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class CartCreate(BaseModel):
    commodityId: int = Field(..., alias="commodity_id")
    quantity: int = 1

    class Config:
        populate_by_name = True

class CartUpdate(BaseModel):
    quantity: int

class CartOut(BaseModel):
    id: Optional[int] = None
    userId: Optional[int] = Field(None, alias="user_id")
    commodityId: int = Field(..., alias="commodity_id")
    commodityName: str = ""  # 安卓端需要
    commodityImage: Optional[str] = Field(None, alias="commodity_image")
    price: float = 0.0  # 安卓端需要
    quantity: int = 1
    
    class Config:
        from_attributes = True
        populate_by_name = True

class CartDetailOut(CartOut):
    commodity: Optional[dict] = None

