from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from typing import Optional

from core.database import get_db
from core.security import decode_access_token
import jwt as pyjwt
from schemas.address import AddressCreate, AddressUpdate
from crud.address import get_addresses, create_address, update_address, delete_address, set_default

router = APIRouter(prefix="/address", tags=["Address"])

def _require_user_id(authorization: Optional[str]) -> int:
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

@router.get("/list")
def list_addresses(
    db: Session = Depends(get_db),
    authorization: Optional[str] = Header(None)
):
    user_id = _require_user_id(authorization)
    items = get_addresses(db, user_id)
    return {"code": 0, "message": "success", "data": [ 
        {
            "id": a.id,
            "receiver": a.receiver,
            "phone": a.phone,
            "detail": a.detail,
            "tag": a.tag,
            "is_default": a.is_default or 0
        } for a in items
    ]}

@router.post("/add")
def add_address(
    addr: AddressCreate,
    db: Session = Depends(get_db),
    authorization: Optional[str] = Header(None)
):
    user_id = _require_user_id(authorization)
    a = create_address(db, user_id, addr)
    return {"code": 0, "message": "success", "data": {
        "id": a.id, "receiver": a.receiver, "phone": a.phone, "detail": a.detail, "tag": a.tag, "is_default": a.is_default or 0
    }}

@router.post("/update/{id}")
def edit_address(
    id: int,
    update: AddressUpdate,
    db: Session = Depends(get_db),
    authorization: Optional[str] = Header(None)
):
    user_id = _require_user_id(authorization)
    a = update_address(db, user_id, id, update)
    if not a:
        raise HTTPException(status_code=404, detail="Address not found")
    return {"code": 0, "message": "success", "data": {
        "id": a.id, "receiver": a.receiver, "phone": a.phone, "detail": a.detail, "tag": a.tag, "is_default": a.is_default or 0
    }}

@router.delete("/delete/{id}")
def remove_address(
    id: int,
    db: Session = Depends(get_db),
    authorization: Optional[str] = Header(None)
):
    user_id = _require_user_id(authorization)
    ok = delete_address(db, user_id, id)
    if not ok:
        raise HTTPException(status_code=404, detail="Address not found")
    return {"code": 0, "message": "success", "data": None}

@router.post("/default/{id}")
def make_default(
    id: int,
    db: Session = Depends(get_db),
    authorization: Optional[str] = Header(None)
):
    user_id = _require_user_id(authorization)
    ok = set_default(db, user_id, id)
    if not ok:
        raise HTTPException(status_code=404, detail="Address not found")
    return {"code": 0, "message": "success", "data": None}
