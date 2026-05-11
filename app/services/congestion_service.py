from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, status

from app.db.supabase import get_supabase
from app.models.congestion import CongestionCreate, CongestionSummary


COOLDOWN_MINUTES = 30  # 같은 유저가 같은 바에 재제보 가능한 최소 간격


def create_congestion_report(bar_id: str, user_id: str, payload: CongestionCreate) -> dict:
    supabase = get_supabase()

    # 바 존재 여부 확인
    bar = supabase.table("bars").select("id").eq("id", bar_id).maybe_single().execute()
    if not bar.data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="바를 찾을 수 없습니다.")

    # 쿨다운 확인 (30분 이내 동일 유저 재제보 차단)
    cooldown_threshold = (datetime.now(timezone.utc) - timedelta(minutes=COOLDOWN_MINUTES)).isoformat()
    recent = (
        supabase.table("congestion_reports")
        .select("id, created_at")
        .eq("bar_id", bar_id)
        .eq("user_id", user_id)
        .gte("created_at", cooldown_threshold)
        .maybe_single()
        .execute()
    )
    if recent.data:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"{COOLDOWN_MINUTES}분 이내에 이미 혼잡도를 제보했습니다.",
        )

    result = (
        supabase.table("congestion_reports")
        .insert(
            {
                "bar_id": bar_id,
                "user_id": user_id,
                "level": payload.level.value,
            }
        )
        .select()
        .single()
        .execute()
    )

    if not result.data:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="혼잡도 저장에 실패했습니다.",
        )

    return result.data


def get_congestion_summary(bar_id: str) -> CongestionSummary:
    supabase = get_supabase()

    # 바 존재 여부 확인
    bar = supabase.table("bars").select("id").eq("id", bar_id).maybe_single().execute()
    if not bar.data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="바를 찾을 수 없습니다.")

    # 최신 제보 1건
    latest = (
        supabase.table("congestion_reports")
        .select("level, created_at")
        .eq("bar_id", bar_id)
        .order("created_at", desc=True)
        .limit(1)
        .execute()
    )

    # 최근 1시간 제보 수
    one_hour_ago = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
    count_result = (
        supabase.table("congestion_reports")
        .select("id", count="exact")
        .eq("bar_id", bar_id)
        .gte("created_at", one_hour_ago)
        .execute()
    )

    latest_data = latest.data[0] if latest.data else None

    return CongestionSummary(
        bar_id=bar_id,
        latest_level=latest_data["level"] if latest_data else None,
        latest_reported_at=latest_data["created_at"] if latest_data else None,
        report_count_1h=count_result.count or 0,
    )
