from sqlalchemy.orm import Session
from crud.user import create_user as cru_create_user

def create_user(db: Session, user):
    # 可以写复杂业务
    # 例如：检查是否存在、发送消息、日志
    return cru_create_user(db, user)
