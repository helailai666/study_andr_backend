from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime
import uuid
from models.order import Order
from models.order_item import OrderItem
from schemas.order import OrderCreate, OrderStatusUpdate
from models.commodity import Commodity

def generate_order_no():
    return f"ORD{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:8].upper()}"

def create_order(db: Session, user_id: int, order: OrderCreate):
    order_no = generate_order_no()
    
    # 兼容字段名
    m_id = getattr(order, 'merchantId', None) or getattr(order, 'm_id', None)
    if not m_id:
        raise ValueError("merchantId is required")
    
    # 先计算总金额（以数据库价格为准）
    commodity_ids = []
    items_normalized = []
    for item in order.items:
        commodity_id = getattr(item, 'commodityId', None) or getattr(item, 'commodity_id', None)
        quantity = getattr(item, 'quantity', 1)
        items_normalized.append((commodity_id, quantity))
        if commodity_id is not None:
            commodity_ids.append(commodity_id)
    prices = {}
    if commodity_ids:
        db_commodities = db.query(Commodity).filter(Commodity.id.in_(commodity_ids)).all()
        prices = {c.id: float(c.price) for c in db_commodities}
    total_amount = 0.0
    for commodity_id, quantity in items_normalized:
        price = prices.get(commodity_id, 0.0)
        total_amount += price * quantity
    
    db_order = Order(
        m_id=m_id,
        user_id=user_id,
        order_no=order_no,
        amount=total_amount,
        address=order.address,
        remark=order.remark,
        pay_method=getattr(order, 'pay_method', None),
        status=0  # 已接单
    )
    db.add(db_order)
    db.flush()
    
    # 创建订单项
    for commodity_id, quantity in items_normalized:
        price = prices.get(commodity_id, 0.0)
        
        db_item = OrderItem(
            order_id=db_order.id,
            commodity_id=commodity_id,
            quantity=quantity,
            price=price
        )
        db.add(db_item)
    
    db.commit()
    db.refresh(db_order)
    return db_order

def get_order_by_id(db: Session, order_id: int):
    return db.query(Order).filter(Order.id == order_id).first()

def get_orders_by_user(db: Session, user_id: int, skip: int = 0, limit: int = 100):
    return db.query(Order).filter(Order.user_id == user_id).order_by(Order.create_time.desc()).offset(skip).limit(limit).all()

def get_orders_by_merchant(db: Session, merchant_id: int, skip: int = 0, limit: int = 100, status: int = None):
    query = db.query(Order).filter(Order.m_id == merchant_id)
    if status is not None:
        query = query.filter(Order.status == status)
    return query.order_by(Order.create_time.desc()).offset(skip).limit(limit).all()

def update_order_status(db: Session, order_id: int, status_update: OrderStatusUpdate):
    db_order = get_order_by_id(db, order_id)
    if not db_order:
        return None
    db_order.status = status_update.status
    db.commit()
    db.refresh(db_order)
    return db_order

def pay_order(db: Session, order_id: int, pay_method: str):
    db_order = get_order_by_id(db, order_id)
    if not db_order:
        return None
    db_order.pay_status = 1
    db_order.pay_method = pay_method
    db.commit()
    db.refresh(db_order)
    return db_order

def get_all_orders(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Order).order_by(Order.create_time.desc()).offset(skip).limit(limit).all()

def get_merchant_dashboard_stats(db: Session, merchant_id: int, date: datetime = None):
    query = db.query(Order).filter(Order.m_id == merchant_id)
    if date:
        query = query.filter(func.date(Order.create_time) == date.date())
    
    total_orders = query.count()
    total_amount = query.with_entities(func.sum(Order.amount)).scalar() or 0
    
    return {
        "total_orders": total_orders,
        "total_amount": float(total_amount)
    }

