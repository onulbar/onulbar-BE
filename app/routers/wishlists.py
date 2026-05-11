from fastapi import APIRouter, Depends, status

from app.core.dependencies import get_current_user
from app.models.wishlist import WishlistCreate, WishlistItem, WishlistWithBar
from app.services.wishlist_service import add_wishlist, get_wishlists, remove_wishlist

router = APIRouter()


@router.get("", response_model=list[WishlistWithBar])
async def list_wishlists(current_user: dict = Depends(get_current_user)):
    """내 위시리스트 조회 (바 정보 포함, 최신순)"""
    return get_wishlists(user_id=current_user["id"])


@router.post("", response_model=WishlistItem, status_code=status.HTTP_201_CREATED)
async def create_wishlist(
    payload: WishlistCreate,
    current_user: dict = Depends(get_current_user),
):
    """위시리스트에 바 추가"""
    return add_wishlist(user_id=current_user["id"], payload=payload)


@router.post("/{bar_id}", response_model=WishlistItem, status_code=status.HTTP_201_CREATED)
async def create_wishlist_by_path(
    bar_id: str,
    current_user: dict = Depends(get_current_user),
):
    """위시리스트에 바 추가 (bar_id를 path로 전달)"""
    return add_wishlist(user_id=current_user["id"], payload=WishlistCreate(bar_id=bar_id))


@router.delete("/{bar_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_wishlist(
    bar_id: str,
    current_user: dict = Depends(get_current_user),
):
    """위시리스트에서 바 제거"""
    remove_wishlist(user_id=current_user["id"], bar_id=bar_id)
