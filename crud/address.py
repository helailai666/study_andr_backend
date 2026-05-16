from sqlalchemy.orm import Session
from models.user_address import UserAddress
from schemas.address import AddressCreate, AddressUpdate

def get_addresses(db: Session, user_id: int):
    return db.query(UserAddress).filter(UserAddress.user_id == user_id).order_by(UserAddress.is_default.desc(), UserAddress.create_time.desc()).all()

def create_address(db: Session, user_id: int, addr: AddressCreate):
    if addr.is_default:
        # 清除之前的默认
        db.query(UserAddress).filter(UserAddress.user_id == user_id, UserAddress.is_default == 1).update({"is_default": 0})
    db_addr = UserAddress(
        user_id=user_id,
        receiver=addr.receiver,
        phone=addr.phone,
        detail=addr.detail,
        tag=addr.tag,
        is_default=addr.is_default or 0
    )
    db.add(db_addr)
    db.commit()
    db.refresh(db_addr)
    return db_addr

def update_address(db: Session, user_id: int, addr_id: int, update: AddressUpdate):
    db_addr = db.query(UserAddress).filter(UserAddress.id == addr_id, UserAddress.user_id == user_id).first()
    if not db_addr:
        return None
    if update.is_default == 1:
        db.query(UserAddress).filter(UserAddress.user_id == user_id, UserAddress.is_default == 1).update({"is_default": 0})
    for k, v in update.model_dump(exclude_unset=True).items():
        setattr(db_addr, k, v)
    db.commit()
    db.refresh(db_addr)
    return db_addr

def delete_address(db: Session, user_id: int, addr_id: int):
    db_addr = db.query(UserAddress).filter(UserAddress.id == addr_id, UserAddress.user_id == user_id).first()
    if not db_addr:
        return False
    db.delete(db_addr)
    db.commit()
    return True

def set_default(db: Session, user_id: int, addr_id: int):
    db.query(UserAddress).filter(UserAddress.user_id == user_id, UserAddress.is_default == 1).update({"is_default": 0})
    updated = db.query(UserAddress).filter(UserAddress.user_id == user_id, UserAddress.id == addr_id).update({"is_default": 1})
    db.commit()
    return updated > 0
