from fastapi import HTTPException, status

from app.db.supabase import get_supabase
from app.models.wishlist import WishlistCreate


def get_wishlists(user_id: str) -> list[dict]:
    supabase = get_supabase()

    result = (
        supabase.table("wishlists")
        .select(
            "id, bar_id, created_at, "
            "bars(id, name, address, lat, lng, vibe, seat_type, newbie_friendly, hunting_vibe, recreation)"
        )
        .eq("user_id", user_id)
        .order("created_at", desc=True)
        .execute()
    )

    # Supabase join 결과: bars 키를 bar 로 rename
    items = []
    for row in result.data or []:
        bar_data = row.get("bars")
        if not bar_data:
            continue
        items.append(
            {
                "id": row["id"],
                "bar_id": row["bar_id"],
                "created_at": row["created_at"],
                "bar": bar_data,
            }
        )
    return items


def add_wishlist(user_id: str, payload: WishlistCreate) -> dict:
    supabase = get_supabase()

    # 바 존재 여부 확인
    bar = (
        supabase.table("bars")
        .select("id")
        .eq("id", payload.bar_id)
        .maybe_single()
        .execute()
    )
    if not bar or not bar.data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="바를 찾을 수 없습니다.")

    # 중복 확인
    existing = (
        supabase.table("wishlists")
        .select("id")
        .eq("user_id", user_id)
        .eq("bar_id", payload.bar_id)
        .maybe_single()
        .execute()
    )
    if existing and existing.data:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="이미 위시리스트에 추가된 바입니다.",
        )

    supabase.table("wishlists").insert({"user_id": user_id, "bar_id": payload.bar_id}).execute()

    result = (
        supabase.table("wishlists")
        .select("*")
        .eq("user_id", user_id)
        .eq("bar_id", payload.bar_id)
        .maybe_single()
        .execute()
    )

    if not result or not result.data:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="위시리스트 저장에 실패했습니다.",
        )

    return result.data


def remove_wishlist(user_id: str, bar_id: str) -> None:
    supabase = get_supabase()

    existing = (
        supabase.table("wishlists")
        .select("id")
        .eq("user_id", user_id)
        .eq("bar_id", bar_id)
        .maybe_single()
        .execute()
    )
    if not existing or not existing.data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="위시리스트에 없는 바입니다.",
        )

    supabase.table("wishlists").delete().eq("user_id", user_id).eq("bar_id", bar_id).execute()
