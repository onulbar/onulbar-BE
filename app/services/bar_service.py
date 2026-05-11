from fastapi import HTTPException, status

from app.db.supabase import get_supabase
from app.models.bar import VibeTag
from app.services.distance_service import attach_distance


def get_bars(
    mood: str | None = None,
    lat: float | None = None,
    lng: float | None = None,
) -> list[dict]:
    supabase = get_supabase()
    query = supabase.table("bars").select(
        "id, name, address, lat, lng, vibe, seat_type, newbie_friendly, hunting_vibe, recreation"
    )

    # mood → vibe 필터
    if mood:
        try:
            vibe_value = VibeTag(mood).value
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"유효하지 않은 mood 값입니다: {mood}",
            )
        query = query.eq("vibe", vibe_value)

    result = query.execute()
    bars = result.data or []

    # 위치 기반 거리 계산 및 정렬
    if lat is not None and lng is not None:
        bars = attach_distance(bars, lat, lng)

    return bars


def get_bar_detail(bar_id: str) -> dict:
    supabase = get_supabase()
    result = (
        supabase.table("bars")
        .select("*")
        .eq("id", bar_id)
        .maybe_single()
        .execute()
    )

    if not result.data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="바를 찾을 수 없습니다.",
        )

    return result.data
