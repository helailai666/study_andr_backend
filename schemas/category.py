from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class CategoryCreate(BaseModel):
    m_id: int
    name: str
    sort_order: Optional[int] = 0

class CategoryOut(BaseModel):
    id: int
    m_id: int
    name: str
    sort_order: int
    create_time: datetime
    
    class Config:
        from_attributes = True

