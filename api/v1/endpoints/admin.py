from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from core.database import get_db
from crud.merchant import get_merchant_by_id
from models.merchant import Merchant
from models.user import User
from models.order import Order
from models.commodity import Commodity
from schemas.merchant import MerchantOut

router = APIRouter(prefix="/admin", tags=["Admin"])


def _merchant_to_admin_dict(merchant):
    return {
        "id": merchant.id,
        "m_username": merchant.m_username,
        "name": merchant.name,
        "header": merchant.header,
        "address": merchant.address,
        "description": merchant.description,
        "phone": merchant.phone,
        "opening_hours": merchant.opening_hours,
        "tags": merchant.tags,
        "license": merchant.license,
        "delivery_fee": float(merchant.delivery_fee) if getattr(merchant, "delivery_fee", None) is not None else None,
        "min_order_amount": float(merchant.min_order_amount) if getattr(merchant, "min_order_amount", None) is not None else None,
        "status": merchant.status if merchant.status is not None else 0,
        "create_time": merchant.create_time.isoformat() if merchant.create_time else None,
        "update_time": merchant.update_time.isoformat() if merchant.update_time else None,
        "is_open": bool(merchant.is_open) if merchant.is_open is not None else False,
    }


@router.get("/merchant/list")
def get_admin_merchant_list(
    status: Optional[str] = Query(None, description="状态筛选：0 审核中，1 正常，2 锁定"),
    page: Optional[int] = Query(None, ge=1, description="页码（前端表格参数）"),
    skip: Optional[int] = Query(None, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    # 兼容前端传 status="" 的情况，空字符串按未筛选处理
    status_value: Optional[int] = None
    if status not in (None, ""):
        try:
            status_value = int(status)
        except ValueError:
            raise HTTPException(status_code=422, detail="status must be an integer")
    # 兼容 page + limit 分页参数；若显式传了 skip，优先使用 skip
    if skip is None:
        page_value = page if page is not None else 1
        skip = (page_value - 1) * limit

    query = db.query(Merchant)
    if status_value is not None:
        query = query.filter(Merchant.status == status_value)

    total = query.count()
    merchants = query.offset(skip).limit(limit).all()

    # 兼容 layui table 默认返回协议：code=0, msg, count, data
    return {
        "code": 0,
        "msg": "",
        "count": total,
        "data": [_merchant_to_admin_dict(m) for m in merchants]
    }

@router.post("/merchant/approve/{id}")
def approve_merchant(id: int, db: Session = Depends(get_db)):
    merchant = get_merchant_by_id(db, id)
    if not merchant:
        raise HTTPException(status_code=404, detail="Merchant not found")
    merchant.status = 1  # 正常
    db.commit()
    db.refresh(merchant)
    return _merchant_to_admin_dict(merchant)

@router.post("/merchant/reject/{id}")
def reject_merchant(id: int, db: Session = Depends(get_db)):
    merchant = get_merchant_by_id(db, id)
    if not merchant:
        raise HTTPException(status_code=404, detail="Merchant not found")
    merchant.status = 2  # 锁定
    db.commit()
    db.refresh(merchant)
    return _merchant_to_admin_dict(merchant)

@router.get("/order/list")
def get_admin_order_list(
    page: int | None = Query(None, ge=1, description="页码（前端表格参数）"),
    skip: int | None = Query(None, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    order_no: Optional[str] = Query(None, description="订单号搜索"),
    db: Session = Depends(get_db)
):
    if skip is None:
        page_value = page if page is not None else 1
        skip = (page_value - 1) * limit

    query = db.query(Order)
    if order_no:
        query = query.filter(Order.order_no.like(f"%{order_no}%"))
    query = query.order_by(Order.create_time.desc())
    total = query.count()
    orders = query.offset(skip).limit(limit).all()

    return {
        "code": 0,
        "msg": "",
        "count": total,
        "data": [
            {
                "id": o.id,
                "order_no": o.order_no,
                "m_id": o.m_id,
                "user_id": o.user_id,
                "amount": float(o.amount),
                "status": o.status,
                "create_time": o.create_time.isoformat() if o.create_time else None
            } for o in orders
        ]
    }

@router.get("/user/list")
def get_admin_user_list(
    page: int | None = Query(None, ge=1, description="页码（前端表格参数）"),
    skip: int | None = Query(None, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    if skip is None:
        page_value = page if page is not None else 1
        skip = (page_value - 1) * limit

    query = db.query(User).order_by(User.create_time.desc())
    total = query.count()
    users = query.offset(skip).limit(limit).all()

    return {
        "code": 0,
        "msg": "",
        "count": total,
        "data": [
            {
                "id": u.id,
                "username": u.username,
                "email": u.email,
                "status": u.status,
                "create_time": u.create_time.isoformat() if u.create_time else None
            } for u in users
        ]
    }

@router.get("/commodity/list")
def get_admin_commodity_list(
    merchant_id: int | None = Query(None, description="按商家过滤"),
    page: int | None = Query(None, ge=1, description="页码（前端表格参数）"),
    skip: int | None = Query(None, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    if skip is None:
        page_value = page if page is not None else 1
        skip = (page_value - 1) * limit

    query = db.query(Commodity)
    if merchant_id is not None:
        query = query.filter(Commodity.m_id == merchant_id)
    total = query.count()
    items = query.order_by(Commodity.create_time.desc()).offset(skip).limit(limit).all()

    return {
        "code": 0,
        "msg": "",
        "count": total,
        "data": [
            {
                "id": c.id,
                "mId": c.m_id,
                "name": c.name,
                "price": float(c.price),
                "status": c.status,
                "stock": c.stock,
                "createTime": c.create_time.isoformat() if c.create_time else None
            } for c in items
        ]
    }

@router.get("/stats")
def get_admin_stats(db: Session = Depends(get_db)):
    """获取统计数据"""
    from sqlalchemy import func
    from models.merchant import Merchant
    from models.order import Order
    
    # 统计商家
    total_merchants = db.query(Merchant).count()
    pending_merchants = db.query(Merchant).filter(Merchant.status == 0).count()
    
    # 统计用户
    total_users = db.query(User).count()
    
    # 统计订单
    total_orders = db.query(Order).count()
    today_orders = db.query(Order).filter(
        func.date(Order.create_time) == func.curdate()
    ).count()
    
    # 统计营业额
    total_revenue = db.query(func.sum(Order.amount)).scalar() or 0
    today_revenue = db.query(func.sum(Order.amount)).filter(
        func.date(Order.create_time) == func.curdate()
    ).scalar() or 0
    
    return {
        "total_merchants": total_merchants,
        "pending_merchants": pending_merchants,
        "total_users": total_users,
        "total_orders": total_orders,
        "today_orders": today_orders,
        "total_revenue": float(total_revenue),
        "today_revenue": float(today_revenue)
    }

