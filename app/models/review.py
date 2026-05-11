from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field


class MoodTag(str, Enum):
    quiet = "quiet"            # 조용한 혼술
    social = "social"          # 소셜 모드
    recreation = "recreation"  # 레크레이션
    drink = "drink"            # 술 탐구


class ReviewCreate(BaseModel):
    mood_tag: MoodTag
    rating: int = Field(..., ge=1, le=5)
    content: str = Field(..., min_length=1, max_length=500)


class ReviewResponse(BaseModel):
    id: str
    bar_id: str
    user_id: str
    mood_tag: MoodTag
    rating: int
    content: str
    is_reported: bool
    created_at: datetime

    class Config:
        from_attributes = True


class MyReviewResponse(ReviewResponse):
    bar_name: str | None = None
