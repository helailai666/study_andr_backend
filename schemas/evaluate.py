from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class EvaluateCreate(BaseModel):
    commodity_id: int
    order_id: Optional[int] = None
    description: Optional[str] = None
    image: Optional[str] = None
    rating: int = 5

class EvaluateOut(BaseModel):
    id: int
    commodity_id: int
    order_id: Optional[int]
    user_id: int
    description: Optional[str]
    image: Optional[str]
    rating: int
    create_time: datetime
    
    class Config:
        from_attributes = True

