from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # App
    APP_NAME: str = "오늘바 API"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False

    # Supabase
    SUPABASE_URL: str
    SUPABASE_KEY: str                        # .env: supabase_key (service role)

    # JWT
    JWT_SECRET: str                          # .env: jwt_secret
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 60 * 24 * 7   # 7일

    # Kakao OAuth
    KAKAO_REST_API_KEY: str                  # .env: KAKAO_REST_API_KEY
    KAKAO_CLIENT_SECRET: str                 # .env: KAKAO_CLIENT_SECRET
    KAKAO_REDIRECT_URI: str = "http://localhost:5173/auth/callback"

    # CORS
    FRONTEND_URL: str = "http://localhost:5173"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"                     # .env에 정의되지 않은 키 무시


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
