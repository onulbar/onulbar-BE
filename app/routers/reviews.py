from fastapi import APIRouter, Depends, status

from app.core.dependencies import get_current_user
from app.models.review import MyReviewResponse, ReviewCreate, ReviewResponse
from app.services.review_service import create_review, get_bar_reviews, get_my_reviews, report_review

router = APIRouter()


@router.get("/reviews/me", response_model=list[MyReviewResponse])
async def list_my_reviews(current_user: dict = Depends(get_current_user)):
    """내가 작성한 후기 목록 조회 (바 이름 포함, 최신순)"""
    return get_my_reviews(user_id=current_user["id"])


@router.get("/bars/{bar_id}/reviews", response_model=list[ReviewResponse])
async def list_reviews(bar_id: str):
    """
    바의 리뷰 목록 조회 (신고된 리뷰 제외, 최신순)
    """
    return get_bar_reviews(bar_id)


@router.post(
    "/bars/{bar_id}/reviews",
    response_model=ReviewResponse,
    status_code=status.HTTP_201_CREATED,
)
async def write_review(
    bar_id: str,
    payload: ReviewCreate,
    current_user: dict = Depends(get_current_user),
):
    """
    리뷰 작성 (로그인 필수, 바당 1회)
    """
    return create_review(bar_id=bar_id, user_id=current_user["id"], payload=payload)


@router.post(
    "/{review_id}/report",
    status_code=status.HTTP_200_OK,
)
async def report(
    review_id: str,
    current_user: dict = Depends(get_current_user),
):
    """
    리뷰 신고 (로그인 필수, 본인 리뷰 신고 불가)
    """
    report_review(review_id=review_id, user_id=current_user["id"])
    return {"message": "신고가 접수되었습니다."}
