from fastapi import APIRouter, Depends, HTTPException, Query, Header
from sqlalchemy.orm import Session
from typing import List, Optional

from core.database import get_db
from crud.commodity import (
    create_commodity, get_commodity_by_id, update_commodity,
    delete_commodity, get_commodities_by_merchant, search_commodities
)
from schemas.commodity import CommodityCreate, CommodityUpdate, CommodityOut
from core.security import decode_access_token
import jwt as pyjwt

router = APIRouter(prefix="/commodity", tags=["Commodity"])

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

# 商家端接口
@router.get("/merchant/list")
def get_merchant_commodity_list(
    merchant_id: Optional[int] = Query(None, description="商家ID（从token获取）"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db),
    authorization: Optional[str] = Header(None)
):
    # 安卓端从token获取merchant_id
    if not merchant_id:
        merchant_id = _get_merchant_id_from_auth(authorization)
    commodities = get_commodities_by_merchant(db, merchant_id, skip, limit)
    return {
        "code": 200,
        "message": "success",
        "data": [_commodity_to_dict(c) for c in commodities]
    }

@router.post("/merchant/add")
def add_commodity(commodity: CommodityCreate, db: Session = Depends(get_db)):
    # 兼容字段名
    if hasattr(commodity, 'mId') and not hasattr(commodity, 'm_id'):
        commodity.m_id = commodity.mId
    if not commodity.m_id:
        commodity.m_id = 1  # TODO: 从token获取
    db_commodity = create_commodity(db, commodity)
    return {
        "code": 200,
        "message": "success",
        "data": _commodity_to_dict(db_commodity)
    }

@router.post("/merchant/update/{id}")
def update_commodity_by_id(
    id: int,
    commodity_update: CommodityUpdate,
    db: Session = Depends(get_db)
):
    result = update_commodity(db, id, commodity_update)
    if not result:
        raise HTTPException(status_code=404, detail="Commodity not found")
    return {
        "code": 200,
        "message": "success",
        "data": _commodity_to_dict(result)
    }

@router.post("/merchant/status/{id}")
def update_commodity_status(
    id: int,
    status: int = Query(..., description="0 下架，1 上架，2 售罄"),
    db: Session = Depends(get_db)
):
    commodity_update = CommodityUpdate(status=status)
    result = update_commodity(db, id, commodity_update)
    if not result:
        raise HTTPException(status_code=404, detail="Commodity not found")
    return {
        "code": 200,
        "message": "success",
        "data": None
    }

@router.delete("/merchant/delete/{id}")
def delete_commodity_by_id(id: int, db: Session = Depends(get_db)):
    result = delete_commodity(db, id)
    if not result:
        raise HTTPException(status_code=404, detail="Commodity not found")
    return {
        "code": 200,
        "message": "success",
        "data": None
    }

# 顾客端接口
@router.get("/search")
def search_commodity(
    q: Optional[str] = Query(None, description="搜索关键词"),
    merchant_id: Optional[int] = Query(None, description="商家ID"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db)
):
    commodities = search_commodities(db, q, merchant_id, skip, limit)
    return {
        "code": 200,
        "message": "success",
        "data": [_commodity_to_dict(c) for c in commodities]
    }

@router.get("/detail/{id}")
def get_commodity_detail(id: int, db: Session = Depends(get_db)):
    commodity = get_commodity_by_id(db, id)
    if not commodity:
        raise HTTPException(status_code=404, detail="Commodity not found")
    return {
        "code": 200,
        "message": "success",
        "data": _commodity_to_dict(commodity)
    }

@router.get("/list")
def get_commodity_list(
    merchant_id: Optional[int] = Query(None, description="商家ID"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db)
):
    if merchant_id:
        commodities = get_commodities_by_merchant(db, merchant_id, skip, limit)
    else:
        commodities = search_commodities(db, None, None, skip, limit)
    return {
        "code": 200,
        "message": "success",
        "data": [_commodity_to_dict(c) for c in commodities]
    }

