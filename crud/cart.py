from sqlalchemy.orm import Session
from models.cart import Cart
from schemas.cart import CartCreate, CartUpdate

def _resolve_commodity_id(cart: CartCreate) -> int:
    cid = getattr(cart, "commodityId", None)
    if cid is None:
        # 兼容 alias
        try:
            cid = cart.dict(by_alias=True).get("commodity_id")
        except Exception:
            cid = getattr(cart, "commodity_id", None)
    return int(cid) if cid is not None else None

def create_cart(db: Session, user_id: int, cart: CartCreate):
    commodity_id = _resolve_commodity_id(cart)
    if not commodity_id:
        raise ValueError("commodity_id is required")
    # 检查是否已存在
    existing = db.query(Cart).filter(
        Cart.user_id == user_id,
        Cart.commodity_id == commodity_id
    ).first()
    
    if existing:
        existing.quantity += cart.quantity
        db.commit()
        db.refresh(existing)
        return existing
    
    db_cart = Cart(
        user_id=user_id,
        commodity_id=commodity_id,
        quantity=cart.quantity
    )
    db.add(db_cart)
    db.commit()
    db.refresh(db_cart)
    return db_cart

def get_carts_by_user(db: Session, user_id: int):
    return db.query(Cart).filter(Cart.user_id == user_id).all()

def get_cart_by_id(db: Session, cart_id: int):
    return db.query(Cart).filter(Cart.id == cart_id).first()

def update_cart(db: Session, cart_id: int, cart_update: CartUpdate):
    db_cart = get_cart_by_id(db, cart_id)
    if not db_cart:
        return None
    db_cart.quantity = cart_update.quantity
    db.commit()
    db.refresh(db_cart)
    return db_cart

def delete_cart(db: Session, cart_id: int):
    db_cart = get_cart_by_id(db, cart_id)
    if not db_cart:
        return None
    db.delete(db_cart)
    db.commit()
    return db_cart

def clear_cart_by_user(db: Session, user_id: int):
    db.query(Cart).filter(Cart.user_id == user_id).delete()
    db.commit()

