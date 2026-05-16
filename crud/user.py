# app/crud/user.py
from sqlalchemy.orm import Session
from models.user import User
from schemas.user import UserCreate, UserUpdate
from core.security import get_password_hash

def create_user(db: Session, user: UserCreate):
    db_user = User(
        username=user.username,
        email=user.email,
        password=get_password_hash(user.password)
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()

def update_user(db: Session, user_id: int, update: UserUpdate):
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        return None
    if update.username is not None:
        db_user.username = update.username
    if update.remark is not None:
        db_user.remark = update.remark
    if update.status is not None:
        db_user.status = update.status
    if update.avatar is not None:
        db_user.avatar = update.avatar
    db.commit()
    db.refresh(db_user)
    return db_user
