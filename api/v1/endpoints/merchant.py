from fastapi import APIRouter, Depends, HTTPException, Query, Header
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional

from core.database import get_db
from crud.merchant import get_merchant_by_id, update_merchant
from crud.order import get_merchant_dashboard_stats, get_orders_by_merchant
from crud.commodity import get_commodities_by_merchant
from crud.commodity import create_commodity, update_commodity, delete_commodity, get_commodity_by_id
from schemas.merchant import MerchantUpdate, MerchantOut
from schemas.commodity import CommodityCreate, CommodityUpdate
from core.security import decode_access_token
import jwt as pyjwt
from models.merchant import Merchant

router = APIRouter(prefix="/merchant", tags=["Merchant"])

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


def _commodity_to_dict(commodity):
    return {
        "id": commodity.id,
        "mId": commodity.m_id,
        "name": commodity.name,
        "image": commodity.image,
        "price": float(commodity.price),
        "description": commodity.description,
        "status": commodity.status if commodity.status is not None else 1,
        "createTime": commodity.create_time.isoformat() if commodity.create_time else None,
        "updateTime": commodity.update_time.isoformat() if commodity.update_time else None,
        "category": commodity.category.name if getattr(commodity, "category", None) else None,
    }

@router.get("/public/list")
def list_merchants_public(
    q: Optional[str] = Query(None, description="按名称模糊搜索"),
    is_open: Optional[bool] = Query(None, description="只看营业中"),
    tags: Optional[str] = Query(None, description="按标签包含过滤，逗号分隔"),
    page: Optional[int] = Query(None, ge=1),
    skip: Optional[int] = Query(None, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    if skip is None:
        page_value = page if page is not None else 1
        skip = (page_value - 1) * limit
    query = db.query(Merchant).filter(Merchant.status == 1)
    if q:
        query = query.filter(Merchant.name.ilike(f"%{q}%"))
    if is_open is not None:
        query = query.filter(Merchant.is_open == (1 if is_open else 0))
    if tags:
        # 简单包含匹配
        for t in [x.strip() for x in tags.split(",") if x.strip()]:
            query = query.filter(Merchant.tags.ilike(f"%{t}%"))
    total = query.count()
    merchants = query.order_by(Merchant.create_time.desc()).offset(skip).limit(limit).all()
    def _to_dict(m: Merchant):
        return {
            "id": m.id,
            "name": m.name,
            "header": m.header,
            "address": m.address,
            "tags": m.tags,
            "isOpen": bool(m.is_open) if m.is_open is not None else False,
            "deliveryFee": float(m.delivery_fee) if getattr(m, "delivery_fee", None) is not None else None,
            "minOrderAmount": float(m.min_order_amount) if getattr(m, "min_order_amount", None) is not None else None,
        }
    return {
        "code": 0,
        "message": "success",
        "count": total,
        "data": [_to_dict(m) for m in merchants]
    }

@router.get("/public/detail/{id}")
def merchant_public_detail(
    id: int,
    db: Session = Depends(get_db)
):
    m = db.query(Merchant).filter(Merchant.id == id, Merchant.status == 1).first()
    if not m:
        raise HTTPException(status_code=404, detail="Merchant not found")
    return {
        "code": 0,
        "message": "success",
        "data": {
            "id": m.id,
            "name": m.name,
            "header": m.header,
            "address": m.address,
            "tags": m.tags,
            "openingHours": m.opening_hours,
            "deliveryFee": float(m.delivery_fee) if getattr(m, "delivery_fee", None) is not None else None,
            "minOrderAmount": float(m.min_order_amount) if getattr(m, "min_order_amount", None) is not None else None,
            "isOpen": bool(m.is_open) if m.is_open is not None else False
        }
    }

@router.get("/profile/detail")
def get_merchant_profile_detail(
    merchant_id: Optional[int] = Query(None, description="商家ID（从token获取）"),
    db: Session = Depends(get_db),
    authorization: Optional[str] = Header(None)
):
    if not merchant_id:
        merchant_id = _get_merchant_id_from_auth(authorization)
    m = get_merchant_by_id(db, merchant_id)
    if not m:
        raise HTTPException(status_code=404, detail="Merchant not found")
    return {
        "code": 0,
        "message": "success",
        "data": {
            "id": m.id,
            "mUsername": m.m_username,
            "name": m.name,
            "header": m.header,
            "address": m.address,
            "description": m.description,
            "phone": m.phone,
            "openingHours": m.opening_hours,
            "tags": m.tags,
            "license": m.license,
            "deliveryFee": float(m.delivery_fee) if getattr(m, "delivery_fee", None) is not None else None,
            "minOrderAmount": float(m.min_order_amount) if getattr(m, "min_order_amount", None) is not None else None,
            "status": m.status if m.status is not None else 0,
            "createTime": m.create_time.isoformat() if m.create_time else None,
            "updateTime": m.update_time.isoformat() if m.update_time else None,
            "isOpen": bool(m.is_open) if m.is_open is not None else False,
        }
    }

@router.get("/dashboard")
def get_merchant_dashboard(
    merchant_id: Optional[int] = Query(None, description="商家ID（可选，从token获取）"),
    date: Optional[str] = Query(None, description="日期 YYYY-MM-DD"),
    db: Session = Depends(get_db),
    authorization: Optional[str] = Header(None)
):
    # 安卓端从token获取merchant_id，这里暂时使用默认值
    if not merchant_id:
        merchant_id = _get_merchant_id_from_auth(authorization)
    
    merchant = get_merchant_by_id(db, merchant_id)
    if not merchant:
        raise HTTPException(status_code=404, detail="Merchant not found")
    
    # 获取统计数据
    target_date = None
    if date:
        try:
            target_date = datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid date format")
    
    today_stats = get_merchant_dashboard_stats(db, merchant_id, datetime.now())
    total_stats = get_merchant_dashboard_stats(db, merchant_id, None)
    
    # 获取今日订单列表
    today = datetime.now()
    today_orders = get_orders_by_merchant(db, merchant_id, 0, 100)
    today_count = len([o for o in today_orders if o.create_time.date() == today.date()])
    
    # 获取热销商品（简化版）
    commodities = get_commodities_by_merchant(db, merchant_id, 0, 10)
    
    # 匹配安卓端的 DashboardData 格式
    return {
        "code": 0,
        "message": "success",
        "data": {
        "todayOrders": today_count,
        "todayRevenue": today_stats.get("total_amount", 0.0),
        "totalOrders": total_stats.get("total_orders", 0),
        "totalRevenue": total_stats.get("total_amount", 0.0),
        "topCommodities": [
            {
                "commodityId": c.id,
                "commodityName": c.name,
                "sales": 0  # TODO: 需要统计销量
            } for c in commodities[:10]
        ]
        }
    }

@router.post("/profile/update")
def update_merchant_profile(
    merchant: MerchantUpdate,  # 安卓端直接传Merchant对象
    merchant_id: Optional[int] = Query(None, description="商家ID（从token获取）"),
    db: Session = Depends(get_db),
    authorization: Optional[str] = Header(None)
):
    # 安卓端从token获取merchant_id
    if not merchant_id:
        merchant_id = _get_merchant_id_from_auth(authorization)
    
    result = update_merchant(db, merchant_id, merchant)
    if not result:
        raise HTTPException(status_code=404, detail="Merchant not found")
    merchant_out = {
        "id": result.id,
        "mUsername": result.m_username,
        "password": None,
        "name": result.name,
        "header": result.header,
        "address": result.address,
        "description": result.description,
        "status": result.status if result.status is not None else 0,
        "createTime": result.create_time.isoformat() if result.create_time else None,
        "updateTime": result.update_time.isoformat() if result.update_time else None,
        "isOpen": bool(result.is_open) if result.is_open is not None else False,
    }
    return {
        "code": 0,
        "message": "success",
        "data": merchant_out
    }

@router.post("/open")
def set_merchant_open_status(
    open: bool = Query(..., description="营业状态（安卓端使用Boolean）"),
    merchant_id: Optional[int] = Query(None, description="商家ID（从token获取）"),
    db: Session = Depends(get_db),
    authorization: Optional[str] = Header(None)
):
    # 安卓端从token获取merchant_id
    if not merchant_id:
        merchant_id = _get_merchant_id_from_auth(authorization)
    
    merchant = get_merchant_by_id(db, merchant_id)
    if not merchant:
        raise HTTPException(status_code=404, detail="Merchant not found")
    
    # 转换Boolean到int
    merchant.is_open = 1 if open else 0
    db.commit()
    db.refresh(merchant)
    return {
        "code": 0,
        "message": "success",
        "data": None
    }


@router.get("/commodity/list")
def get_merchant_commodity_list_compat(
    merchant_id: Optional[int] = Query(None, description="商家ID（从token获取）"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db),
    authorization: Optional[str] = Header(None)
):
    if not merchant_id:
        merchant_id = _get_merchant_id_from_auth(authorization)
    commodities = get_commodities_by_merchant(db, merchant_id, skip, limit)
    return {
        "code": 0,
        "message": "success",
        "data": [_commodity_to_dict(c) for c in commodities]
    }


@router.post("/commodity/add")
def add_commodity_compat(
    commodity: CommodityCreate,
    db: Session = Depends(get_db),
    authorization: Optional[str] = Header(None)
):
    if not commodity.m_id:
        merchant_id = _get_merchant_id_from_auth(authorization)
        commodity.m_id = merchant_id
    db_commodity = create_commodity(db, commodity)
    return {
        "code": 0,
        "message": "success",
        "data": _commodity_to_dict(db_commodity)
    }


@router.post("/commodity/update/{id}")
def update_commodity_compat(
    id: int,
    commodity_update: CommodityUpdate,
    db: Session = Depends(get_db)
):
    result = update_commodity(db, id, commodity_update)
    if not result:
        raise HTTPException(status_code=404, detail="Commodity not found")
    return {
        "code": 0,
        "message": "success",
        "data": _commodity_to_dict(result)
    }


@router.post("/commodity/status/{id}")
def update_commodity_status_compat(
    id: int,
    status: int = Query(..., description="0 下架，1 上架，2 售罄"),
    db: Session = Depends(get_db)
):
    commodity_update = CommodityUpdate(status=status)
    result = update_commodity(db, id, commodity_update)
    if not result:
        raise HTTPException(status_code=404, detail="Commodity not found")
    return {
        "code": 0,
        "message": "success",
        "data": None
    }


@router.delete("/commodity/delete/{id}")
def delete_commodity_compat(id: int, db: Session = Depends(get_db)):
    result = delete_commodity(db, id)
    if not result:
        raise HTTPException(status_code=404, detail="Commodity not found")
    return {
        "code": 0,
        "message": "success",
        "data": None
    }

@router.post("/auto_accept")
def set_auto_accept(
    merchant_id: int = Query(..., description="商家ID"),
    auto_accept: int = Query(..., description="0 手动接单，1 自动接单"),
    db: Session = Depends(get_db)
):
    merchant = get_merchant_by_id(db, merchant_id)
    if not merchant:
        raise HTTPException(status_code=404, detail="Merchant not found")
    merchant.auto_accept = auto_accept
    db.commit()
    db.refresh(merchant)
    return {"message": "Auto accept setting updated", "auto_accept": auto_accept}

