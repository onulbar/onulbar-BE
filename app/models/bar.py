from enum import Enum
from pydantic import BaseModel


class VibeTag(str, Enum):
    quiet = "quiet"
    social = "social"
    recreation = "recreation"
    drink = "drink"


class SeatType(str, Enum):
    counter = "counter"
    table = "table"
    mixed = "mixed"


class BartenderStyle(str, Enum):
    chatty = "chatty"
    quiet = "quiet"
    professional = "professional"


class BarBase(BaseModel):
    name: str
    address: str
    lat: float
    lng: float
    vibe: str | None = None
    seat_type: str | None = None
    bartender_style: str | None = None
    newbie_friendly: int = 0
    hunting_vibe: bool = False
    recreation: bool = False
    specialty: str | None = None
    instagram_url: str | None = None


class BarResponse(BarBase):
    id: str

    class Config:
        from_attributes = True


class BarListResponse(BaseModel):
    id: str
    name: str
    address: str
    lat: float
    lng: float
    vibe: str | None = None
    seat_type: str | None = None
    newbie_friendly: int
    hunting_vibe: bool
    recreation: bool
    distance_m: float | None = None  # 거리 필터 사용 시 채워짐

    class Config:
        from_attributes = True
