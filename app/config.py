import os
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    MODE: str = os.getenv("MODE", "DEV")
    DOCS_USER: str = os.getenv("DOCS_USER", "admin")
    DOCS_PASSWORD: str = os.getenv("DOCS_PASSWORD", "admin123")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "fallback_secret")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    DATABASE_URL: str = os.getenv("DATABASE_URL")

    class Config:
        env_file = ".env"

settings = Settings()