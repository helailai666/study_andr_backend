# app/schemas/user.py
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str

class UserUpdate(BaseModel):
    username: Optional[str] = None
    remark: Optional[str] = None
    status: Optional[int] = None
    avatar: Optional[str] = None

class UserOut(BaseModel):
    id: Optional[int] = None
    username: str
    password: Optional[str] = None
    remark: Optional[str] = None
    status: Optional[int] = 1
    avatar: Optional[str] = None
    createTime: Optional[str] = Field(None, alias="create_time")
    updateTime: Optional[str] = Field(None, alias="update_time")

    class Config:
        from_attributes = True
        populate_by_name = True  # 允许使用字段名或别名
    
    @classmethod
    def from_orm_with_datetime(cls, obj):
        """从ORM对象创建，自动转换datetime为字符串"""
        data = {
            "id": obj.id,
            "username": obj.username,
            "password": None,  # 不返回密码
            "remark": obj.remark,
            "status": obj.status if obj.status is not None else 1,
            "avatar": getattr(obj, "avatar", None),
            "createTime": obj.create_time.isoformat() if obj.create_time else None,
            "updateTime": obj.update_time.isoformat() if obj.update_time else None,
        }
        return cls(**data)
