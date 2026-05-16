from fastapi import APIRouter, Depends, HTTPException, Query, Header
from sqlalchemy.orm import Session
from typing import List

from core.database import get_db
from crud.evaluate import create_evaluate, get_evaluates_by_commodity
from schemas.evaluate import EvaluateCreate, EvaluateOut
from core.security import decode_access_token
import jwt as pyjwt

router = APIRouter(prefix="/evaluate", tags=["Evaluate"])

def _get_user_id_from_auth(authorization: str) -> int:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Missing token")
    token = authorization.split(" ", 1)[1]
    try:
        payload = decode_access_token(token)
    except pyjwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except pyjwt.InvalidTokenError:
        raise HTTPException(status_code=403, detail="Invalid token")
    user_id = payload.get("user_id")
    if not user_id:
        raise HTTPException(status_code=403, detail="Invalid user token")
    return int(user_id)

@router.post("/add")
def add_evaluate(
    evaluate: EvaluateCreate,
    user_id: int = None,  # 兼容参数
    db: Session = Depends(get_db),
    authorization: str = Header(None)
):
    if not user_id:
        user_id = _get_user_id_from_auth(authorization)
    ev = create_evaluate(db, user_id, evaluate)
    return {"code": 0, "message": "success", "data": ev}

@router.get("/commodity/{commodity_id}")
def get_commodity_evaluates(
    commodity_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db)
):
    items = get_evaluates_by_commodity(db, commodity_id, skip, limit)
    return {"code": 0, "message": "success", "data": items}

