from fastapi import APIRouter, Depends, HTTPException, Query, Header
from sqlalchemy.orm import Session
from typing import List, Optional

from core.database import get_db
from crud.order import (
    create_order, get_order_by_id, get_orders_by_user,
    get_orders_by_merchant, update_order_status, pay_order, get_all_orders
)
from crud.cart import get_carts_by_user, clear_cart_by_user
from crud.commodity import get_commodity_by_id
from schemas.order import OrderCreate, OrderPay, OrderStatusUpdate, OrderOut, OrderDetailOut
from core.security import decode_access_token
import jwt as pyjwt

router = APIRouter(prefix="/order", tags=["Order"])

def _get_user_id_from_auth(authorization: Optional[str]) -> int:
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

def _get_merchant_id_from_auth(authorization: Optional[str]) -> int:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Missing token")
    token = authorization.split(" ", 1)[1]
    try:
        payload = decode_access_token(token)
    except pyjwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except pyjwt.InvalidTokenError:
        raise HTTPException(status_code=403, detail="Invalid token")
    merchant_id = payload.get("merchant_id")
    if not merchant_id:
        raise HTTPException(status_code=403, detail="Invalid merchant token")
    return int(merchant_id)

@router.post("/create")
def create_order_from_cart(
    order: OrderCreate,
    user_id: int = None,
    db: Session = Depends(get_db),
    authorization: Optional[str] = Header(None)
):
    if not user_id:
        user_id = _get_user_id_from_auth(authorization)
    
    # 验证商品（已在crud中处理，这里可以跳过或做额外验证）
    
    db_order = create_order(db, user_id, order)
    # 清空购物车
    try:
        clear_cart_by_user(db, user_id)
    except Exception:
        pass
    
    # 转换为安卓端需要的格式
    order_dict = {
        "id": db_order.id,
        "mId": db_order.m_id,
        "userId": db_order.user_id,
        "amount": float(db_order.amount),
        "status": db_order.status,
        "address": db_order.address,
        "remark": db_order.remark,
        "createTime": db_order.create_time.isoformat() if db_order.create_time else None,
        "updateTime": db_order.update_time.isoformat() if db_order.update_time else None,
    }
    
    # 如果是单商品订单，填充商品信息
    if db_order.order_items and len(db_order.order_items) == 1:
        item = db_order.order_items[0]
        commodity = get_commodity_by_id(db, item.commodity_id)
        if commodity:
            order_dict["commodityId"] = commodity.id
            order_dict["commodityName"] = commodity.name
            order_dict["commodityImage"] = commodity.image
            order_dict["quantity"] = item.quantity
    
    # 填充商家名称
    if db_order.merchant:
        order_dict["merchantName"] = db_order.merchant.name
    
    return {
        "code": 0,
        "message": "success",
        "data": order_dict
    }

@router.post("/pay")
def pay_order_endpoint(
    id: int = Query(..., description="订单ID"),  # 安卓端使用Query参数
    db: Session = Depends(get_db)
):
    # 安卓端使用 Query 参数传递订单ID
    result = pay_order(db, id, "wechat")  # 默认支付方式，实际应该从请求中获取
    if not result:
        raise HTTPException(status_code=404, detail="Order not found")
    return {
        "code": 0,
        "message": "success",
        "data": None
    }

@router.get("/list")
def get_order_list(
    type: Optional[str] = Query(None, description="类型：user/merchant（安卓端使用）"),
    user_id: Optional[int] = Query(None, description="用户ID（顾客端）"),
    merchant_id: Optional[int] = Query(None, description="商家ID（商家端）"),
    status: Optional[int] = Query(None, description="订单状态"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db),
    authorization: Optional[str] = Header(None)
):
    # 安卓端使用 type 参数，后端兼容
    orders = []
    if type == "user" or user_id:
        if not user_id:
            user_id = _get_user_id_from_auth(authorization)
        orders = get_orders_by_user(db, user_id, skip, limit)
    elif type == "merchant" or merchant_id:
        if not merchant_id:
            merchant_id = _get_merchant_id_from_auth(authorization)
        orders = get_orders_by_merchant(db, merchant_id, skip, limit, status)
    else:
        # 默认返回当前用户的订单
        user_id = _get_user_id_from_auth(authorization)
        orders = get_orders_by_user(db, user_id, skip, limit)
    
    # 转换为安卓端需要的格式
    result = []
    for order in orders:
        order_dict = {
            "id": order.id,
            "mId": order.m_id,
            "userId": order.user_id,
            "amount": float(order.amount),
            "status": order.status,
            "address": order.address,
            "remark": order.remark,
            "createTime": order.create_time.isoformat() if order.create_time else None,
            "updateTime": order.update_time.isoformat() if order.update_time else None,
        }
        
        # 如果是单商品订单，填充商品信息
        if order.order_items and len(order.order_items) == 1:
            item = order.order_items[0]
            commodity = get_commodity_by_id(db, item.commodity_id)
            if commodity:
                order_dict["commodityId"] = commodity.id
                order_dict["commodityName"] = commodity.name
                order_dict["commodityImage"] = commodity.image
                order_dict["quantity"] = item.quantity
        
        # 填充商家名称
        if order.merchant:
            order_dict["merchantName"] = order.merchant.name
        
        result.append(order_dict)
    
    return {
        "code": 0,
        "message": "success",
        "data": result
    }

@router.get("/detail/{id}")
def get_order_detail(id: int, db: Session = Depends(get_db)):
    order = get_order_by_id(db, id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    # 转换为安卓端需要的格式
    order_dict = {
        "id": order.id,
        "mId": order.m_id,
        "userId": order.user_id,
        "amount": float(order.amount),
        "status": order.status,
        "address": order.address,
        "remark": order.remark,
        "createTime": order.create_time.isoformat() if order.create_time else None,
        "updateTime": order.update_time.isoformat() if order.update_time else None,
    }
    
    # 如果是单商品订单，填充商品信息
    if order.order_items and len(order.order_items) == 1:
        item = order.order_items[0]
        commodity = get_commodity_by_id(db, item.commodity_id)
        if commodity:
            order_dict["commodityId"] = commodity.id
            order_dict["commodityName"] = commodity.name
            order_dict["commodityImage"] = commodity.image
            order_dict["quantity"] = item.quantity
    
    # 填充商家名称
    if order.merchant:
        order_dict["merchantName"] = order.merchant.name
    
    return {
        "code": 0,
        "message": "success",
        "data": order_dict
    }

@router.post("/status/{id}")
def update_order_status_endpoint(
    id: int,
    status_update: OrderStatusUpdate,
    db: Session = Depends(get_db),
    authorization: Optional[str] = Header(None)
):
    _get_merchant_id_from_auth(authorization)
    db_order = update_order_status(db, id, status_update)
    if not db_order:
        raise HTTPException(status_code=404, detail="Order not found")
    return {
        "code": 0,
        "message": "success",
        "data": None
    }

@router.post("/urge/{id}")
def urge_order(id: int, db: Session = Depends(get_db), authorization: Optional[str] = Header(None)):
    _get_user_id_from_auth(authorization)
    # 催单功能，可以发送通知
    order = get_order_by_id(db, id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return {
        "code": 0,
        "message": "success",
        "data": None
    }

