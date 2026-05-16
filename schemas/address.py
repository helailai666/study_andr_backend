from pydantic import BaseModel
from typing import Optional

class AddressCreate(BaseModel):
    receiver: str
    phone: str
    detail: str
    tag: Optional[str] = None
    is_default: Optional[int] = 0

class AddressUpdate(BaseModel):
    receiver: Optional[str] = None
    phone: Optional[str] = None
    detail: Optional[str] = None
    tag: Optional[str] = None
    is_default: Optional[int] = None

class AddressOut(BaseModel):
    id: int
    receiver: str
    phone: str
    detail: str
    tag: Optional[str] = None
    is_default: int = 0

    class Config:
        from_attributes = True
