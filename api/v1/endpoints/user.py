from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from api.deps import get_db
from schemas.user import UserCreate,UserOut
from services.user_service import create_user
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