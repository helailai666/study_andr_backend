# api/v1/endpoints/auth.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from core.database import get_db
from crud.user import create_user
from schemas.user import UserCreate
from crud.merchant import get_merchant_by_username, create_merchant
from schemas.auth import UserRegister, UserLogin, MerchantRegister, MerchantLogin, TokenResponse
from schemas.user import UserOut
from schemas.merchant import MerchantOut
from core.security import verify_password, create_access_token

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/user/register")
def user_register(data: UserRegister, db: Session = Depends(get_db)):
    # 检查用户名是否已存在（安卓端只传 username，不传 email）
    from models.user import User
    existing = db.query(User).filter(User.username == data.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="Username already registered")
    
    # 转换为 UserCreate，这里为兼容数据库仍然填充一个占位 email
    fake_email = f"{data.username}@example.com"
    user_create = UserCreate(
        username=data.username,
        email=fake_email,
        password=data.password
    )
    user = create_user(db, user_create)
    
    # 手动构建返回数据，避免验证错误
    user_out = {
        "id": user.id,
        "username": user.username,
        "password": None,
        "remark": user.remark,
        "status": user.status if user.status is not None else 1,
        "avatar": getattr(user, "avatar", None),
        "createTime": user.create_time.isoformat() if user.create_time else None,
        "updateTime": user.update_time.isoformat() if user.update_time else None,
    }
    
    return {
        "code": 200,
        "message": "success",
        "data": user_out
    }

@router.post("/user/login")
def user_login(data: UserLogin, db: Session = Depends(get_db)):
    # 安卓端使用username登录
    from models.user import User
    user = db.query(User).filter(User.username == data.username).first()
    
    if not user or not verify_password(data.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = create_access_token({"sub": user.email, "user_id": user.id, "type": "user"})
    
    # 安卓端期望的LoginResponse格式
    # 手动构建用户数据，避免验证错误
    user_out = {
        "id": user.id,
        "username": user.username,
        "password": None,
        "remark": user.remark,
        "status": user.status if user.status is not None else 1,
        "avatar": getattr(user, "avatar", None),
        "createTime": user.create_time.isoformat() if user.create_time else None,
        "updateTime": user.update_time.isoformat() if user.update_time else None,
    }
    
    return {
        "code": 200,
        "message": "success",
        "data": user_out,
        "token": token
    }

@router.post("/merchant/register")
def merchant_register(data: MerchantRegister, db: Session = Depends(get_db)):
    # 检查商家是否已存在
    existing = get_merchant_by_username(db, data.m_username)
    if existing:
        raise HTTPException(status_code=400, detail="Merchant username already registered")
    
    merchant = create_merchant(db, data)
    
    # 手动构建返回数据，避免验证错误
    merchant_out = {
        "id": merchant.id,
        "mUsername": merchant.m_username,
        "password": None,
        "name": merchant.name,
        "header": merchant.header,
        "address": merchant.address,
        "description": merchant.description,
        "status": merchant.status if merchant.status is not None else 0,
        "createTime": merchant.create_time.isoformat() if merchant.create_time else None,
        "updateTime": merchant.update_time.isoformat() if merchant.update_time else None,
        "isOpen": bool(merchant.is_open) if merchant.is_open is not None else False,
    }
    
    return {
        "code": 200,
        "message": "success",
        "data": merchant_out
    }

@router.post("/merchant/login")
def merchant_login(data: MerchantLogin, db: Session = Depends(get_db)):
    merchant = get_merchant_by_username(db, data.m_username)
    if not merchant or not verify_password(data.password, merchant.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if merchant.status != 1:
        raise HTTPException(status_code=403, detail="Merchant not approved")
    
    token = create_access_token({"sub": merchant.m_username, "merchant_id": merchant.id, "type": "merchant"})
    
    # 安卓端期望的格式，手动构建数据避免验证错误
    merchant_out = {
        "id": merchant.id,
        "mUsername": merchant.m_username,
        "password": None,
        "name": merchant.name,
        "header": merchant.header,
        "address": merchant.address,
        "description": merchant.description,
        "status": merchant.status if merchant.status is not None else 0,
        "createTime": merchant.create_time.isoformat() if merchant.create_time else None,
        "updateTime": merchant.update_time.isoformat() if merchant.update_time else None,
        "isOpen": bool(merchant.is_open) if merchant.is_open is not None else False,
    }
    
    return {
        "code": 200,
        "message": "success",
        "data": merchant_out,
        "token": token
    }
