from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str
    DEBUG: bool = True
    AUTO_CREATE_TABLES: bool = True
    JWT_SECRET: str = "secret"

    class Config:
        env_file = ".env"

settings = Settings()
