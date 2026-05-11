from fastapi import HTTPException, status

from app.db.supabase import get_supabase
from app.models.review import ReviewCreate


def get_bar_reviews(bar_id: str) -> list[dict]:
    supabase = get_supabase()

    # 바 존재 여부 확인
    bar = supabase.table("bars").select("id").eq("id", bar_id).maybe_single().execute()
    if not bar or not bar.data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="바를 찾을 수 없습니다.")

    result = (
        supabase.table("reviews")
        .select("*")
        .eq("bar_id", bar_id)
        .eq("is_reported", False)
        .order("created_at", desc=True)
        .execute()
    )
    return result.data or []


def get_my_reviews(user_id: str) -> list[dict]:
    supabase = get_supabase()
    result = (
        supabase.table("reviews")
        .select("*, bars(name)")
        .eq("user_id", user_id)
        .order("created_at", desc=True)
        .execute()
    )
    items = []
    for row in result.data or []:
        bar = row.pop("bars", None)
        row["bar_name"] = bar["name"] if bar else None
        items.append(row)
    return items


def create_review(bar_id: str, user_id: str, payload: ReviewCreate) -> dict:
    supabase = get_supabase()

    # 바 존재 여부 확인
    bar = supabase.table("bars").select("id").eq("id", bar_id).maybe_single().execute()
    if not bar or not bar.data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="바를 찾을 수 없습니다.")

    # 같은 유저가 같은 바에 이미 리뷰를 남긴 경우 차단
    existing = (
        supabase.table("reviews")
        .select("id")
        .eq("bar_id", bar_id)
        .eq("user_id", user_id)
        .maybe_single()
        .execute()
    )
    if existing and existing.data:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="이미 이 바에 리뷰를 작성했습니다.",
        )

    supabase.table("reviews").insert(
        {
            "bar_id": bar_id,
            "user_id": user_id,
            "mood_tag": payload.mood_tag.value,
            "rating": payload.rating,
            "content": payload.content,
            "is_reported": False,
        }
    ).execute()

    result = (
        supabase.table("reviews")
        .select("*")
        .eq("bar_id", bar_id)
        .eq("user_id", user_id)
        .maybe_single()
        .execute()
    )

    if not result or not result.data:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="리뷰 저장에 실패했습니다.",
        )

    return result.data


def report_review(review_id: str, user_id: str) -> dict:
    supabase = get_supabase()

    review = (
        supabase.table("reviews")
        .select("*")
        .eq("id", review_id)
        .maybe_single()
        .execute()
    )

    if not review or not review.data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="리뷰를 찾을 수 없습니다.")

    if review.data["user_id"] == user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="본인 리뷰는 신고할 수 없습니다.",
        )

    if review.data["is_reported"]:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="이미 신고된 리뷰입니다.",
        )

    supabase.table("reviews").update({"is_reported": True}).eq("id", review_id).execute()

    result = (
        supabase.table("reviews")
        .select("*")
        .eq("id", review_id)
        .maybe_single()
        .execute()
    )

    return result.data
