from datetime import datetime
from pydantic import BaseModel


class UserBase(BaseModel):
    kakao_id: str
    nickname: str


class UserCreate(UserBase):
    pass


class UserUpdate(BaseModel):
    nickname: str | None = None
    last_login: datetime | None = None


class UserResponse(BaseModel):
    id: str
    kakao_id: str
    nickname: str
    created_at: datetime
    last_login: datetime | None = None

    class Config:
        from_attributes = True
