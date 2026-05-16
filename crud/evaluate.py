from sqlalchemy.orm import Session
from models.evaluate import CommodityEvaluate
from schemas.evaluate import EvaluateCreate

def create_evaluate(db: Session, user_id: int, evaluate: EvaluateCreate):
    db_evaluate = CommodityEvaluate(
        commodity_id=evaluate.commodity_id,
        order_id=evaluate.order_id,
        user_id=user_id,
        description=evaluate.description,
        image=evaluate.image,
        rating=evaluate.rating
    )
    db.add(db_evaluate)
    db.commit()
    db.refresh(db_evaluate)
    return db_evaluate

def get_evaluates_by_commodity(db: Session, commodity_id: int, skip: int = 0, limit: int = 100):
    return db.query(CommodityEvaluate).filter(
        CommodityEvaluate.commodity_id == commodity_id
    ).order_by(CommodityEvaluate.create_time.desc()).offset(skip).limit(limit).all()

