from fastapi import APIRouter, Depends, status

from app.core.dependencies import get_current_user
from app.models.congestion import CongestionCreate, CongestionReport, CongestionSummary
from app.services.congestion_service import create_congestion_report, get_congestion_summary

router = APIRouter()


@router.post(
    "/{bar_id}/congestion",
    response_model=CongestionReport,
    status_code=status.HTTP_201_CREATED,
)
async def report_congestion(
    bar_id: str,
    payload: CongestionCreate,
    current_user: dict = Depends(get_current_user),
):
    """
    혼잡도 제보 (로그인 필수, 동일 바 30분 쿨다운)
    """
    return create_congestion_report(bar_id=bar_id, user_id=current_user["id"], payload=payload)


@router.get("/{bar_id}/congestion", response_model=CongestionSummary)
async def get_congestion(bar_id: str):
    """
    바의 현재 혼잡도 요약 조회

    - `latest_level`: 가장 최근 제보 레벨
    - `latest_reported_at`: 최근 제보 시각
    - `report_count_1h`: 최근 1시간 내 제보 수
    """
    return get_congestion_summary(bar_id)
