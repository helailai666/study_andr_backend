from sqlalchemy.orm import Session
from models.category import Category
from schemas.category import CategoryCreate

def create_category(db: Session, category: CategoryCreate):
    db_category = Category(
        m_id=category.m_id,
        name=category.name,
        sort_order=category.sort_order
    )
    db.add(db_category)
    db.commit()
    db.refresh(db_category)
    return db_category

def get_categories_by_merchant(db: Session, merchant_id: int):
    return db.query(Category).filter(Category.m_id == merchant_id).order_by(Category.sort_order).all()

def get_category_by_id(db: Session, category_id: int):
    return db.query(Category).filter(Category.id == category_id).first()

