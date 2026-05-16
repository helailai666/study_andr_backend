from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from typing import List

from core.database import get_db
from crud.cart import (
    create_cart, get_carts_by_user, get_cart_by_id,
    update_cart, delete_cart
)
from crud.commodity import get_commodity_by_id
from schemas.cart import CartCreate, CartUpdate, CartOut, CartDetailOut
from core.security import decode_access_token
import jwt as pyjwt

router = APIRouter(prefix="/cart", tags=["Cart"])

def _get_user_id_from_auth(authorization: str | None) -> int:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Missing token")
    token = authorization.split(" ", 1)[1]
    try:
        payload = decode_access_token(token)
    except pyjwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except pyjwt.InvalidTokenError:
        raise HTTPException(status_code=403, detail="Invalid token")
    user_id = payload.get("user_id")
    if not user_id:
        raise HTTPException(status_code=403, detail="Invalid user token")
    return int(user_id)

@router.get("/list")
def get_cart_list(
    user_id: int = None,  # 兼容旧参数
    db: Session = Depends(get_db),
    authorization: str | None = Header(None)
):
    if not user_id:
        user_id = _get_user_id_from_auth(authorization)
    carts = get_carts_by_user(db, user_id)
    result = []
    for cart in carts:
        commodity = get_commodity_by_id(db, cart.commodity_id)
        # 转换为安卓端需要的格式
        cart_dict = {
            "id": cart.id,
            "userId": cart.user_id,
            "commodityId": cart.commodity_id,
            "merchantId": commodity.m_id if commodity else None,
            "commodityName": commodity.name if commodity else "",
            "commodityImage": commodity.image if commodity else None,
            "price": float(commodity.price) if commodity else 0.0,
            "quantity": cart.quantity
        }
        result.append(cart_dict)
    return {
        "code": 200,
        "message": "success",
        "data": result
    }

@router.post("/add")
def add_to_cart(
    cart: CartCreate,
    user_id: int = None,  # 兼容旧参数
    db: Session = Depends(get_db),
    authorization: str | None = Header(None)
):
    if not user_id:
        user_id = _get_user_id_from_auth(authorization)
    
    # 兼容字段名
    commodity_id = getattr(cart, 'commodityId', None) or getattr(cart, 'commodity_id', None)
    if not commodity_id:
        raise HTTPException(status_code=400, detail="commodityId is required")
    
    # 验证商品是否存在
    commodity = get_commodity_by_id(db, commodity_id)
    if not commodity:
        raise HTTPException(status_code=404, detail="Commodity not found")
    
    # 创建购物车项
    from schemas.cart import CartCreate as CartCreateSchema
    cart_create = CartCreateSchema(commodity_id=commodity_id, quantity=cart.quantity)
    db_cart = create_cart(db, user_id, cart_create)
    
    # 返回安卓端需要的格式
    return {
        "code": 200,
        "message": "success",
        "data": {
        "id": db_cart.id,
        "userId": db_cart.user_id,
        "commodityId": db_cart.commodity_id,
        "merchantId": commodity.m_id if commodity else None,
        "commodityName": commodity.name,
        "commodityImage": commodity.image,
        "price": float(commodity.price),
        "quantity": db_cart.quantity
        }
    }

@router.post("/update/{id}")
def update_cart_item(
    id: int,
    cart_update: CartUpdate,
    db: Session = Depends(get_db),
    authorization: str | None = Header(None)
):
    # 校验token
    _get_user_id_from_auth(authorization)
    db_cart = update_cart(db, id, cart_update)
    if not db_cart:
        raise HTTPException(status_code=404, detail="Cart item not found")
    commodity = get_commodity_by_id(db, db_cart.commodity_id)
    return {
        "code": 200,
        "message": "success",
        "data": {
            "id": db_cart.id,
            "userId": db_cart.user_id,
            "commodityId": db_cart.commodity_id,
            "merchantId": commodity.m_id if commodity else None,
            "commodityName": commodity.name if commodity else "",
            "commodityImage": commodity.image if commodity else None,
            "price": float(commodity.price) if commodity else 0.0,
            "quantity": db_cart.quantity
        }
    }

@router.delete("/delete/{id}")
def delete_cart_item(id: int, db: Session = Depends(get_db), authorization: str | None = Header(None)):
    _get_user_id_from_auth(authorization)
    result = delete_cart(db, id)
    if not result:
        raise HTTPException(status_code=404, detail="Cart item not found")
    return {
        "code": 200,
        "message": "success",
        "data": None
    }

