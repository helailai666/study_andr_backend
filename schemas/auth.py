from pydantic import BaseModel, Field

class UserRegister(BaseModel):
    username: str
    # email: EmailStr
    password: str

class UserLogin(BaseModel):
    username: str  # 安卓端使用username
    password: str

class MerchantRegister(BaseModel):
    m_username: str = Field(..., alias="mUsername")
    password: str

    class Config:
        populate_by_name = True

class MerchantLogin(BaseModel):
    m_username: str = Field(..., alias="username")
    password: str

    class Config:
        populate_by_name = True

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

