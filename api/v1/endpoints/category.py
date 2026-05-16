from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from core.database import get_db
from crud.category import create_category, get_categories_by_merchant
from schemas.category import CategoryCreate, CategoryOut

router = APIRouter(prefix="/commodity/category", tags=["Category"])

@router.get("/list", response_model=List[CategoryOut])
def get_category_list(
    merchant_id: int = Query(..., description="商家ID"),
    db: Session = Depends(get_db)
):
    return get_categories_by_merchant(db, merchant_id)

@router.post("/add", response_model=CategoryOut)
def add_category(category: CategoryCreate, db: Session = Depends(get_db)):
    return create_category(db, category)

