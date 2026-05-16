from sqlalchemy.orm import Session
from models.merchant import Merchant
from schemas.merchant import MerchantCreate, MerchantUpdate
from core.security import get_password_hash

def create_merchant(db: Session, merchant: MerchantCreate):
    db_merchant = Merchant(
        m_username=merchant.m_username,
        password=get_password_hash(merchant.password),
        status=0  # 审核中
    )
    db.add(db_merchant)
    db.commit()
    db.refresh(db_merchant)
    return db_merchant

def get_merchant_by_username(db: Session, m_username: str):
    return db.query(Merchant).filter(Merchant.m_username == m_username).first()

def get_merchant_by_id(db: Session, merchant_id: int):
    return db.query(Merchant).filter(Merchant.id == merchant_id).first()

def update_merchant(db: Session, merchant_id: int, merchant_update: MerchantUpdate):
    db_merchant = get_merchant_by_id(db, merchant_id)
    if not db_merchant:
        return None
    update_data = merchant_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_merchant, key, value)
    db.commit()
    db.refresh(db_merchant)
    return db_merchant

def get_merchants(db: Session, skip: int = 0, limit: int = 100, status: int = None):
    query = db.query(Merchant)
    if status is not None:
        query = query.filter(Merchant.status == status)
    return query.offset(skip).limit(limit).all()

