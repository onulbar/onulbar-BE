from fastapi import APIRouter, Query

from app.models.bar import BarListResponse, BarResponse
from app.services.bar_service import get_bar_detail, get_bars

router = APIRouter()


@router.get("", response_model=list[BarListResponse])
async def list_bars(
    mood: str | None = Query(None, description="분위기 필터 (vibe 태그)"),
    lat: float | None = Query(None, description="현재 위도"),
    lng: float | None = Query(None, description="현재 경도"),
):
    """
    바 목록 조회

    - `mood` 만 전달 → 분위기 필터링
    - `lat` + `lng` 전달 → 거리순 정렬 + distance_m 포함
    - 둘 다 전달 → 필터링 후 거리순 정렬
    """
    return get_bars(mood=mood, lat=lat, lng=lng)


@router.get("/{bar_id}", response_model=BarResponse)
async def get_bar(bar_id: str):
    """바 상세 조회"""
    return get_bar_detail(bar_id)
