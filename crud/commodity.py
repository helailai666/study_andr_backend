from sqlalchemy.orm import Session
from sqlalchemy import or_
from models.commodity import Commodity
from schemas.commodity import CommodityCreate, CommodityUpdate

def create_commodity(db: Session, commodity: CommodityCreate):
    db_commodity = Commodity(
        m_id=commodity.m_id,
        category_id=commodity.category_id,
        name=commodity.name,
        image=commodity.image,
        price=commodity.price,
        description=commodity.description,
        stock=commodity.stock or 0,
        status=1  # 默认上架
    )
    db.add(db_commodity)
    db.commit()
    db.refresh(db_commodity)
    return db_commodity

def get_commodity_by_id(db: Session, commodity_id: int):
    return db.query(Commodity).filter(Commodity.id == commodity_id).first()

def update_commodity(db: Session, commodity_id: int, commodity_update: CommodityUpdate):
    db_commodity = get_commodity_by_id(db, commodity_id)
    if not db_commodity:
        return None
    update_data = commodity_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_commodity, key, value)
    db.commit()
    db.refresh(db_commodity)
    return db_commodity

def delete_commodity(db: Session, commodity_id: int):
    db_commodity = get_commodity_by_id(db, commodity_id)
    if not db_commodity:
        return None
    db.delete(db_commodity)
    db.commit()
    return db_commodity

def get_commodities_by_merchant(db: Session, merchant_id: int, skip: int = 0, limit: int = 100):
    return db.query(Commodity).filter(
        Commodity.m_id == merchant_id,
        Commodity.status == 1  # 只返回上架商品
    ).offset(skip).limit(limit).all()

def search_commodities(db: Session, q: str = None, merchant_id: int = None, skip: int = 0, limit: int = 100):
    query = db.query(Commodity).filter(Commodity.status == 1)
    if merchant_id:
        query = query.filter(Commodity.m_id == merchant_id)
    if q:
        query = query.filter(or_(
            Commodity.name.like(f"%{q}%"),
            Commodity.description.like(f"%{q}%")
        ))
    return query.offset(skip).limit(limit).all()

