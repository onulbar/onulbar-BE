from datetime import datetime
from pydantic import BaseModel

from app.models.bar import BarListResponse


class WishlistCreate(BaseModel):
    bar_id: str


class WishlistItem(BaseModel):
    id: str
    user_id: str
    bar_id: str
    created_at: datetime

    class Config:
        from_attributes = True


class WishlistWithBar(BaseModel):
    id: str
    bar_id: str
    created_at: datetime
    bar: BarListResponse

    class Config:
        from_attributes = True
