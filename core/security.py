# core/security.py
from passlib.context import CryptContext
from datetime import datetime, timedelta
from core.config import settings
import jwt as pyjwt


ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60


pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")
MAX_BCRYPT_LEN = 72  # bcrypt 限制


def truncate_password(password: str, max_bytes: int = 72) -> str:
    encoded = b""
    for ch in password:
        ch_bytes = ch.encode("utf-8")
        if len(encoded) + len(ch_bytes) > max_bytes:
            break
        encoded += ch_bytes
    return encoded.decode("utf-8", errors="ignore")

def get_password_hash(password: str) -> str:
    safe_pwd = truncate_password(password, MAX_BCRYPT_LEN)
    return pwd_context.hash(safe_pwd)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    safe_pwd = truncate_password(plain_password, MAX_BCRYPT_LEN)
    return pwd_context.verify(safe_pwd, hashed_password)


def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return pyjwt.encode(to_encode, settings.JWT_SECRET, algorithm=ALGORITHM)

def decode_access_token(token: str):
    return pyjwt.decode(token, settings.JWT_SECRET, algorithms=[ALGORITHM])