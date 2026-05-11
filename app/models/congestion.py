from datetime import datetime
from enum import Enum
from pydantic import BaseModel


class CongestionLevel(str, Enum):
    empty = "empty"        # 한산
    normal = "normal"      # 보통
    busy = "busy"          # 혼잡
    full = "full"          # 만석


class CongestionCreate(BaseModel):
    level: CongestionLevel


class CongestionReport(BaseModel):
    id: str
    bar_id: str
    user_id: str
    level: CongestionLevel
    created_at: datetime

    class Config:
        from_attributes = True


class CongestionSummary(BaseModel):
    bar_id: str
    latest_level: CongestionLevel | None = None
    latest_reported_at: datetime | None = None
    report_count_1h: int = 0  # 최근 1시간 제보 수
