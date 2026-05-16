from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from core.database import get_db
from schemas.user import UserCreate,UserOut, UserUpdate
from crud.user import create_user, get_user_by_email, update_user
from core.security import get_password_hash

router = APIRouter(prefix="/users", tags=["Users"])

@router.post("/")
def create(user: UserCreate, db: Session = Depends(get_db)):
    return create_user(db, user)


@router.post("/register", response_model=UserOut)
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    existing = get_user_by_email(db, user.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    return create_user(db, user)

@router.post("/profile/update")
def update_profile(
    update: UserUpdate,
    user_id: int = Query(..., description="用户ID"),
    db: Session = Depends(get_db)
):
    result = update_user(db, user_id, update)
    if not result:
        raise HTTPException(status_code=404, detail="User not found")
    return {
        "code": 200,
        "message": "success",
        "data": UserOut.from_orm_with_datetime(result).model_dump(by_alias=True)
    }
